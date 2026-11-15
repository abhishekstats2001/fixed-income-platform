"""Optional Windows Edge smoke test for the default saved M9 desk; isolated profile."""
from pathlib import Path
import json,subprocess
root=Path(__file__).resolve().parents[1]
source=root/'artifacts/m9_exceptions/study/desk/exception_desk.html'
checks='''<script>
try {
 const check=(condition,message)=>{if(!condition)throw new Error(message)};
 check(el('count').textContent.startsWith('527 cases;'),'initial count');
 check(el('rows').children.length===50,'pagination');
 el('source').value='public_history';el('source').oninput();
 check(el('count').textContent.startsWith('478 cases;'),'public filter');
 el('source').value='synthetic';el('source').oninput();
 check(el('count').textContent.startsWith('49 cases;'),'synthetic filter');
 el('status').value='resolved';el('status').oninput();
 check(el('rows').children.length===1,'resolved filter');
 el('rows').children[0].click();
 const detail=JSON.parse(el('details').textContent);
 check(detail.events.length===6,'six-event history');
 check(detail.evidence.is_synthetic===true,'synthetic label');
 el('source').value='';el('status').value='';el('search').value=detail.evidence.case_id;render();
 check(el('rows').children.length===1,'case search');
 el('search').value='';render();el('next').onclick();
 check(el('count').textContent.includes('page 2'),'next page');
 el('previous').onclick();check(el('count').textContent.includes('page 1'),'previous page');
 el('category').value='curve_slope_change';el('category').oninput();
 check([...el('rows').children].every(row=>row.children[2].textContent==='curve_slope_change'),'category filter');
 document.body.setAttribute('data-m9-browser-check','passed');
} catch(error) {document.body.setAttribute('data-m9-browser-check','failed: '+error.message)}
</script>'''
target=root/'.tmp/m9-browser-check.html'
target.write_text(source.read_text(encoding='utf-8').replace('</html>',checks+'</html>'),encoding='utf-8')
edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
common=[str(edge),'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
        '--disable-extensions','--user-data-dir='+str(root/'.tmp/m9-edge-profile')]
result=subprocess.run(common+['--dump-dom',target.as_uri()],capture_output=True,timeout=60)
html=result.stdout.decode('utf-8',errors='replace')
assert result.returncode==0 and 'data-m9-browser-check="passed"' in html, (result.returncode,html[-1500:],result.stderr[-500:])
receipt={'status':'passed','browser':'Microsoft Edge headless','checks':['initial count','50-row pagination','public filter','synthetic filter','resolved filter','case click and six-event history','source label','case-ID search','next/previous page','category filter'],
         'source':'artifacts/m9_exceptions/study/desk/exception_desk.html','no_database_mutation':True}
(root/'artifacts/m9_exceptions/browser-verification.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2))
