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
    parser.add_argument('--output',type=Path,default=ROOT/'artifacts/remediation');args=parser.parse_args()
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
        (args.output/'browser-verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(receipt))
    finally:
        if connection:connection.close()
        process.terminate()
        try:process.wait(timeout=10)
        except subprocess.TimeoutExpired:process.kill()


if __name__=='__main__':main()
