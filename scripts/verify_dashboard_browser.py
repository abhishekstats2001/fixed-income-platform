"""Windows Edge headless rendering check for the running local workstation."""
import argparse
import base64
import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen

import websocket

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--url',default='http://127.0.0.1:8501')
    parser.add_argument('--output',type=Path,default=ROOT/'artifacts/remediation')
    parser.add_argument('--models',action='store_true',help='Also render the three model workspaces')
    parser.add_argument('--walk-forward',action='store_true',help='Render the Phase 5 research workspace')
    parser.add_argument('--evidence',action='store_true',help='Render the final upgrade evidence workspace')
    args=parser.parse_args()
    edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
    if not edge.is_file():raise ValueError('Microsoft Edge is required for this optional Windows rendering check')
    port=9224;origin=f'http://127.0.0.1:{port}'
    process=subprocess.Popen([str(edge),'--headless','--disable-gpu','--no-first-run','--disable-extensions',
        '--remote-debugging-address=127.0.0.1','--remote-debugging-port='+str(port),
        '--remote-allow-origins='+origin,'--user-data-dir='+str(ROOT/'.tmp/application-edge'),
        '--window-size=1600,1100',args.url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW)
    connection=None
    try:
        deadline=time.monotonic()+45
        while time.monotonic()<deadline:
            try:
                with urlopen(origin+'/json',timeout=2) as response:pages=json.load(response)
                page=next(p for p in pages if p['type']=='page' and p['url'].startswith(args.url));break
            except (OSError,StopIteration):time.sleep(.2)
        else:raise RuntimeError('Browser debugging page not available')
        connection=websocket.create_connection(page['webSocketDebuggerUrl'],origin=origin,timeout=15)
        number=0
        def command(method,params=None):
            nonlocal number
            number+=1;identity=number;connection.send(json.dumps({'id':identity,'method':method,'params':params or {}}))
            while True:
                result=json.loads(connection.recv())
                if result.get('id')==identity:
                    if 'error' in result:raise RuntimeError(result['error'])
                    return result.get('result',{})
        command('Page.enable')
        while time.monotonic()<deadline:
            response=command('Runtime.evaluate',{'expression':'document.body.innerText','returnByValue':True})
            text=response.get('result',{}).get('value','')
            # Streamlit's data grid is canvas-rendered, so its cell text is not
            # present in document.body.innerText. Verify the grid DOM separately.
            grid=command('Runtime.evaluate',{'expression':'document.querySelectorAll("[data-testid=stDataFrame]").length','returnByValue':True})
            if '40,020' in text and 'One research workflow' in text and grid.get('result',{}).get('value',0)>0:break
            time.sleep(.25)
        else:
            (ROOT/'.tmp/dashboard-render-debug.txt').write_text(text,encoding='utf-8')
            raise RuntimeError('Dashboard did not render expected overview content; see .tmp/dashboard-render-debug.txt')
        screenshot=command('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
        args.output.mkdir(parents=True,exist_ok=True)
        (args.output/'dashboard_overview.png').write_bytes(base64.b64decode(screenshot['data']))
        receipt={'status':'passed','browser':'Microsoft Edge headless','checks':['React/Streamlit render',
                 'selected observation count','research status','module table'],
                 'screenshot':'dashboard_overview.png','limitations':'Overview rendering only; per-page interactions separately covered by AppTest.'}
        if args.models or args.walk_forward or args.evidence:
            receipt['model_pages']=[]
            pages=[('Short-rate models','short_rates','Model zero yields (decimal continuous rates)'),('Derivatives lab','derivatives','CRR lattice convergence'),('Model portfolio risk','portfolio_risk','Frozen-date loss VaR by method')] if args.models else []
            if args.walk_forward:pages.append(('Walk-forward research','walk_forward','Chronological fold performance'))
            if args.evidence:pages.append(('Project evidence','project_evidence','Archived check counts by family (different check types)'))
            for name,slug,title in pages:
                expression='Array.from(document.querySelectorAll("label")).find(x=>x.innerText.trim()==='+json.dumps(name)+')?.click()'
                command('Runtime.evaluate',{'expression':expression})
                deadline=time.monotonic()+45
                while time.monotonic()<deadline:
                    state=command('Runtime.evaluate',{'expression':'JSON.stringify({heading:document.querySelector("h1")?.innerText,text:document.body.innerText,titles:Array.from(document.querySelectorAll(".js-plotly-plot")).map(x=>x._fullLayout?.title?.text),plots:document.querySelectorAll(".js-plotly-plot").length,errors:document.querySelectorAll("[data-testid=stException]").length})','returnByValue':True})
                    rendered=json.loads(state['result']['value'])
                    # Sidebar has its own h1 and Plotly wraps titles in <b> markup.
                    import re
                    titles=[re.sub('<[^>]+>','',t or '') for t in rendered['titles']]
                    expected_text='Mapped capability groups' if name=='Project evidence' else 'Policy-selected model' if name=='Walk-forward research' else 'Archived example loaded'
                    expected_plots=1 if name=='Project evidence' else 2
                    if title in titles and expected_text in rendered['text'] and rendered['plots']==expected_plots and rendered['errors']==0:break
                    time.sleep(.25)
                else:
                    (ROOT/'.tmp/dashboard-model-render-debug.json').write_text(json.dumps(rendered,indent=2),encoding='utf-8')
                    raise RuntimeError('Model workspace did not render: '+name)
                command('Runtime.evaluate',{'expression':'document.querySelector(".js-plotly-plot").scrollIntoView({block:"center"})'})
                time.sleep(.3)
                screenshot=command('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
                filename='dashboard_'+slug+'.png'
                (args.output/filename).write_bytes(base64.b64decode(screenshot['data']))
                receipt['model_pages'].append({'page':name,'plot_count':rendered['plots'],'chart_titles':rendered['titles'],'screenshot':filename})
            receipt['checks'].append(str(len(pages))+' requested workspaces with expected rendered Plotly chart counts')
            receipt['limitations']='Local synthetic baseline browser rendering; submission/reopening covered by AppTest, HTTP/container flows separately. No claim about a personal GitHub browser session.'
        (args.output/'browser-verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(receipt))
    finally:
        if connection:connection.close()
        process.terminate()
        try:process.wait(timeout=10)
        except subprocess.TimeoutExpired:process.kill()


if __name__=='__main__':main()
