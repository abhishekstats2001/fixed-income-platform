"""Read-only quality checks for the learning deliverables, not financial model tests."""
import argparse,hashlib,json,re,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'.tmp/learning-pdf-tools').is_dir():sys.path.insert(0,str(ROOT/'.tmp/learning-pdf-tools'))
from pypdf import PdfReader
import fitz

def sha(b):return hashlib.sha256(b).hexdigest()
def check(output):
    manifest=json.loads((ROOT/'docs/notebook_learning/manifest.json').read_text(encoding='utf-8'))
    assert len(manifest['guides'])==17
    expected={f'M{i}' for i in range(1,11)}|{f'P{i}' for i in range(7)}
    assert {g['key'] for g in manifest['guides']}==expected
    coverage={};graphs=set();source_symbols=set();source_lines=set();summary=[];layout=[]
    revision=manifest['financial_source_revision']
    for rel,digest in manifest['notebooks'].items():
        raw=(ROOT/rel).read_bytes();assert sha(raw)==digest,rel
        original=subprocess.check_output(['git','show',revision+':'+rel],cwd=ROOT)
        assert raw==original,('original notebook changed',rel)
    for rel,digest in manifest['source_files'].items():
        text=(ROOT/rel).read_text(encoding='utf-8-sig').replace('\r\n','\n')
        assert sha(text.encode())==digest,rel
        original=subprocess.check_output(['git','show',revision+':'+rel],cwd=ROOT).decode('utf-8-sig').replace('\r\n','\n')
        assert text==original,('source changed',rel)
    for g in manifest['guides']:
        text=(ROOT/g['markdown']).read_text(encoding='utf-8');html=(ROOT/g['html']).read_text(encoding='utf-8')
        for rel,digest in g['deliverable_sha256'].items():assert sha((ROOT/rel).read_bytes())==digest,rel
        assert all(f'## {i}.' in text for i in range(1,10)),g['key']
        assert 'base64,' in html or not g['images']
        if g['notebook']:
            n=json.loads((ROOT/'notebooks'/g['notebook']).read_text(encoding='utf-8'))
            plots=sum(1 for cell in n['cells'] for item in cell.get('outputs',[]) if 'image/png' in item.get('data',{}))
            assert '--minimum-plots '+str(plots)+' --output-dir .tmp/learning-rerun-' in text
            for c in g['cells']:
                original=n['cells'][c['cell']-1];source=''.join(original['source'])
                assert original['cell_type']=='code' and sha(source.encode())==c['source_sha256']
                assert c['execution_count']==original.get('execution_count') and c['execution_count'] is not None
                assert [r['code'] for r in c['lines']]==source.splitlines()
                assert [r['line'] for r in c['lines']]==list(range(1,len(source.splitlines())+1))
                assert all(r['explanation'] and r['code'] in text for r in c['lines'])
                for o in c['outputs']:
                    raw=json.dumps(original['outputs'][o['index']],sort_keys=True,ensure_ascii=False).encode()
                    assert sha(raw)==o['sha256']
                coverage.setdefault(g['notebook'],{})[c['cell']]=len(c['lines'])
        for source in g['sources']:
            real=(ROOT/source['path']).read_text(encoding='utf-8-sig').splitlines()
            excerpt=real[source['start']-1:source['end']]
            assert [r['code'] for r in source['lines']]==excerpt
            assert all(r['explanation'] for r in source['lines'])
            source_symbols.add((source['path'],source['symbol']))
            source_lines.update((source['path'],r['line']) for r in source['lines'])
        for im in g['images']:
            assert sha((ROOT/im['path']).read_bytes())==im['sha256'];graphs.add(im['path'])
        # Repository source links and local PNG links must resolve to actual files.
        for label,url in re.findall(r'\[([^\]]*)\]\(([^)]+)\)',text):
            if '/blob/'+revision+'/' in url:
                rel=url.split('/blob/'+revision+'/',1)[1].split('#',1)[0];assert (ROOT/rel).exists(),url
            elif not url.startswith(('http:','https:','#','mailto:')):assert (ROOT/g['markdown']).parent.joinpath(url.split('#')[0]).resolve().exists(),url
        reader=PdfReader(ROOT/g['pdf']);assert len(reader.pages)>3 and not reader.is_encrypted
        assert reader.outline,('PDF bookmarks missing',g['key'])
        alltext='\n'.join(p.extract_text() or '' for p in reader.pages)
        assert 'Line-by-line explanation' in alltext or g['key']=='P0'
        assert 'Interview questions' in alltext and 'Actual recorded results' in alltext
        assert '\ufffd' not in alltext,('replacement glyph',g['key'])
        doc=fitz.open(ROOT/g['pdf']);image_count=0
        for i,page in enumerate(doc):
            assert page.get_text().strip(),('empty page',g['key'],i+1)
            image_count+=len(page.get_images())
            for block in page.get_text('dict')['blocks']:
                if block['type']!=0:continue
                for line in block['lines']:
                    x0,y0,x1,y1=line['bbox']
                    if x0<25 or y0<8 or x1>page.rect.width-24 or y1>page.rect.height-8:
                        layout.append({'guide':g['key'],'page':i+1,'bbox':list(line['bbox']),'text':''.join(s['text'] for s in line['spans'])[:100]})
        assert image_count>=len(g['images']),('missing PDF graphs',g['key'])
        summary.append({'guide':g['key'],'pages':len(reader.pages),'cells':len(g['cells']),'source_symbols':len(g['sources']),'figures':len(g['images']),'pdf':g['pdf']})
    for p in sorted((ROOT/'notebooks').glob('*.ipynb')):
        n=json.loads(p.read_text(encoding='utf-8'));expected_cells={i:len(''.join(c['source']).splitlines()) for i,c in enumerate(n['cells'],1) if c['cell_type']=='code'}
        assert coverage.get(p.name)==expected_cells,('uncovered cells/lines',p.name)
    assert not layout,layout[:10]
    # All historical archive bytes remain identical, including original notebooks.
    sys.path.insert(0,str(ROOT/'src'))
    from fi_platform.validation.upgrade_acceptance import verify_archives
    archives=verify_archives(ROOT)
    result={'status':'passed','scope':'Documentation integrity/coverage/layout; not a fresh financial validation run','financial_source_revision':revision,
      'guides':summary,'total_guides':17,'total_pages':sum(x['pages'] for x in summary),'notebooks':len(coverage),
      'unique_notebook_code_cells':sum(len(v) for v in coverage.values()),'unique_notebook_physical_code_lines':sum(sum(v.values()) for v in coverage.values()),
      'unique_source_symbols':len(source_symbols),'unique_source_lines':len(source_lines),'unique_saved_figures':len(graphs),
      'historical_archives':archives,'pdf_layout_out_of_page_items':layout,'human_visual_review':'Recorded separately after rendered page inspection'}
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in ('guides','historical_archives')},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);check(p.parse_args().output)
