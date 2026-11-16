"""Black-box API/dashboard checks; stdlib only, suitable for container CI."""
import argparse
import json
import os
from pathlib import Path
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--api-url',default='http://127.0.0.1:8000')
    parser.add_argument('--dashboard-url',default='http://127.0.0.1:8501');args=parser.parse_args()
    token=os.environ['FI_API_TOKEN'];review_token=os.environ['FI_REVIEW_TOKEN'];timings=[]
    def call(path,body=None,review=False):
        headers={'Authorization':'Bearer '+token}
        if review:headers['X-Review-Token']=review_token
        if body is not None:headers['Content-Type']='application/json'
        start=time.perf_counter()
        with urlopen(Request(args.api_url+path,data=None if body is None else json.dumps(body).encode(),headers=headers),timeout=120) as response:
            result=json.load(response)
        timings.append({'route':path,'seconds':time.perf_counter()-start})
        return result
    assert call('/health')['status']=='ok'
    assert call('/v1/catalog')['result']['datasets'][0]['rows']==40020
    request=call('/v1/examples/fixed-bond')['result']
    price=call('/v1/pricing',{'request':request})
    assert price['result']['result']['curve_price']['clean_per_100']>0
    assert call('/v1/curves/2022-12-30?method=linear')['result']['status']=='rejected'
    cases=call('/v1/exceptions')['result']['cases']
    case=next(c for c in cases if c['is_synthetic'] and c['investigation_status']=='open')
    path='/v1/exceptions/'+case['case_id']+'/review'
    body={'expected_version':case['version'],'action':'start_review','note':'Automated synthetic acceptance check; not public-data adjudication.'}
    try:call(path,body)
    except HTTPError as exc:assert exc.code==403
    else:raise AssertionError('Unauthenticated review accepted')
    event=call(path,body,review=True)['result'];assert event['version']==case['version']+1
    body.update(expected_version=event['version'],action='resolve',resolution='confirmed_synthetic_injection')
    assert call(path,body,review=True)['result']['status']=='resolved'
    assert call('/v1/reports/validation')['result']['decision']['live_approved'] is False
    with urlopen(args.dashboard_url+'/_stcore/health',timeout=10) as response:assert response.status==200
    # These are measured smoke timings, not throughput/soak certification.
    receipt={'status':'passed','checks':['authenticated HTTP','selected data','bond price','rejected curve',
             'review authentication','durable synthetic investigation','validation restriction','dashboard health'],
             'timings':timings,'limitations':'Single-user acceptance and measured request timings; no load/HA certification.'}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','checks':len(receipt['checks'])}))


if __name__=='__main__':main()
