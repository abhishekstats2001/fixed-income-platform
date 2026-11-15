"""Portable read-only investigation desk, with no external scripts or telemetry."""
import json


def desk_html(snapshot):
    payload=json.dumps(snapshot,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><title>M9 exception investigation desk</title>
<style>body{font:15px system-ui;margin:30px;color:#182a3b;background:#f7f9fc}h1{font-size:26px}select,input,button{padding:8px;margin:5px;border:1px solid #bbc7d4;border-radius:4px}table{border-collapse:collapse;width:100%;background:white}td,th{padding:9px;text-align:left;border-bottom:1px solid #dce2ea}tr:hover{background:#eaf2fa;cursor:pointer}pre{white-space:pre-wrap;background:white;padding:18px;border:1px solid #ccd6e0;max-height:550px;overflow:auto}.note{max-width:1000px;color:#43586b}#count{font-weight:bold;margin:12px 0}.selected{background:#d6e8fa}</style>
<h1>M9 market-data exception desk</h1>
<p class="note">Read-only saved snapshot. Alerts are investigation candidates, not confirmed errors. Synthetic fixtures are explicitly labelled. Review changes are made through the project CLI/ledger, then export a fresh desk. This file does not modify the database or send messages.</p>
<label>Source <select id="source"><option value="">All</option><option>public_history</option><option>synthetic</option></select></label>
<label>Status <select id="status"><option value="">All</option><option>open</option><option>in_review</option><option>resolved</option></select></label>
<label>Category <select id="category"><option value="">All</option></select></label>
<input id="search" placeholder="Date, tenor or case ID" aria-label="Search cases"><button id="previous">Previous</button><button id="next">Next</button>
<div id="count"></div><table><thead><tr><th>Date</th><th>Instrument</th><th>Category</th><th>Source</th><th>Status</th><th>Absolute change (bp)</th></tr></thead><tbody id="rows"></tbody></table>
<h2>Case evidence and investigation history</h2><pre id="details">Select a case above.</pre>
<script id="payload" type="application/json">'''+payload+'''</script>
<script>
const data=JSON.parse(document.getElementById('payload').textContent),byId={};
for(const e of data.events)(byId[e.case_id]??=[]).push(e);
const el=id=>document.getElementById(id);let page=0;
for(const name of [...new Set(data.cases.map(c=>c.category))].sort()){const o=document.createElement('option');o.textContent=name;el('category').appendChild(o)}
function render(){const query=el('search').value.toLowerCase();const rows=data.cases.filter(c=>(!el('source').value||c.source_kind===el('source').value)&&(!el('status').value||c.investigation_status===el('status').value)&&(!el('category').value||c.category===el('category').value)&&[c.observed_on,c.instrument,c.case_id].some(v=>v.toLowerCase().includes(query)));
 page=Math.min(page,Math.max(0,Math.ceil(rows.length/50)-1));el('count').textContent=`${rows.length} cases; page ${page+1} of ${Math.max(1,Math.ceil(rows.length/50))}`;el('rows').replaceChildren();
 for(const c of rows.slice(page*50,(page+1)*50)){const tr=document.createElement('tr');for(const value of [c.observed_on,c.instrument,c.category,c.source_kind,c.investigation_status,c.absolute_change_bps===null?'Not applicable':c.absolute_change_bps.toFixed(4)]){const td=document.createElement('td');td.textContent=value;tr.appendChild(td)}tr.onclick=()=>{el('details').textContent=JSON.stringify({evidence:c,events:byId[c.case_id]||[]},null,2)};el('rows').appendChild(tr)}
 el('previous').disabled=page===0;el('next').disabled=(page+1)*50>=rows.length;
}
for(const id of ['source','status','category','search'])el(id).oninput=()=>{page=0;render()};el('previous').onclick=()=>{page--;render()};el('next').onclick=()=>{page++;render()};render();
</script></html>'''
