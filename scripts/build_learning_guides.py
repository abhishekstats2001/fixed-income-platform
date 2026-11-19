"""Build the requested 17 PDF/HTML/Markdown learning companions from frozen evidence.

Run with Python3.12 and isolated tools listed in docs/notebook_learning/requirements.txt.
Existing notebooks/source/evidence are read-only. No numerical study is rerun here.
"""
from __future__ import annotations
import argparse,ast,base64,hashlib,html,io,json,re,sys,textwrap,subprocess
from pathlib import Path
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'docs/notebook_learning'))
# Optional isolated --target installation; app environment is not modified.
if (ROOT/'.tmp/learning-pdf-tools').is_dir():sys.path.insert(0,str(ROOT/'.tmp/learning-pdf-tools'))
from authoring import GUIDES,SOURCE_REVISION,DATE
import milestones,phases
from line_explanations import annotate
from cell_notes import NOTES
from source_notes import EXTRA,STEPS
for guide_item in GUIDES:guide_item["sources"].extend(EXTRA.get(guide_item["key"],[]))
DOCS=ROOT/'docs/notebook_learning';ASSETS=DOCS/'assets'
BASE=f'https://github.com/abhishekstats2001/fixed-income-platform/blob/{SOURCE_REVISION}/'
COMMON_SCOPE=('Reading edition dated '+DATE+'. Scope: notebook ki har physical code line (blank lines labelled), '
 'selected important source functions, saved outputs and financial interpretation. Entire repository/test/infrastructure '
 'line-by-line coverage is not claimed. Notebook markdown is reproduced as context; its dated future-tense statements '
 'describe its original milestone, not today\'s backlog. These are source-backed teaching explanations, not a fresh model validation run.')


def digest(data):return hashlib.sha256(data).hexdigest()
def text_hash(p):return digest(p.read_text(encoding='utf-8-sig').replace('\r\n','\n').encode())
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def slug(g):
    if g['key']=='P0':return '00_Phase0_Learning_Guide'
    number=g['notebook'].split('_')[0]
    name=g['key'].replace('P','Phase')
    return number+'_'+name+'_Learning_Guide'

def source_block(path,symbol):
    p=ROOT/path;s=p.read_text(encoding='utf-8-sig');tree=ast.parse(s);body=tree.body
    for part in symbol.split('.'):
        n=next(n for n in body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==part)
        body=n.body
    start=min([n.lineno]+[x.lineno for x in getattr(n,'decorator_list',[])])
    raw='\n'.join(s.splitlines()[start-1:n.end_lineno])
    dedented=textwrap.dedent(raw)
    # Source text printed with original indentation; AST parser receives dedented member method.
    annotations=annotate(dedented,start)
    for row,line in zip(annotations,raw.splitlines()):row['code']=line
    return {'path':path,'symbol':symbol,'start':start,'end':n.end_lineno,'source':raw,'lines':annotations,'text_sha256_lf':text_hash(p)}


def clean_output(s):
    # Personal local root is incidental runtime metadata, not numerical evidence.
    # It is explicitly marked; all numerical values and saved display ellipses remain.
    s=s.replace(str(ROOT),'<PROJECT_ROOT>').replace(str(ROOT).replace('\\','/'),'<PROJECT_ROOT>')
    s=re.sub(r'C:\\Users\\Akumar\\source\\git-practice\\fixed-income-platform','<PROJECT_ROOT>',s)
    return s


def contents(g):
    blocks=[];meta={'key':g['key'],'title':g['title'],'notebook':g['notebook'],'cells':[],'sources':[],'images':[]}
    def add(kind,text,**kwargs):blocks.append(dict(kind=kind,text=text,**kwargs))
    def heading(x):add('h2',x)
    add('h1',g['key']+' | '+g['title'])
    add('p','End-to-end learning companion | Hinglish | '+DATE)
    add('p',COMMON_SCOPE)
    add('p','Frozen financial source revision: '+SOURCE_REVISION+'. Original notebook outputs are read directly from this edition\'s unchanged .ipynb; no values are invented or silently refreshed.')
    if g['notebook']:
        add('p','Notebook: ['+g['notebook']+']('+BASE+'notebooks/'+g['notebook']+'). Cell numbers below count all notebook cells, including markdown; line numbers restart inside each code cell.')
    if g['key'] in ('M7','M8'):
        add('callout','VINTAGE NOTE: preserved legacy raw-v1 notebook. Current new-research configuration is config/ml/study_stable.json (bp-8dp-v2); repaired evidence artifacts/remediation_v2; multi-fold final policy in Phase5. Do not mix these results.')
    heading('1. Is milestone/phase mein kya banaya aur kyun')
    for p in g['purpose'].split('\n\n'):add('p',p)
    heading('2. Input se output tak flow')
    add('p',g['flow'])
    add('p','Padhne ka order: pehle objective/units; phir key results; phir ek cell at a time code aur output; uske baad source function deep dive. Last mein answers cover karke exercises solve karo. Notebook fresh run ke liye full project and pinned notebook environment chahiye; PDF/HTML reading ko Python server nahi chahiye.')
    heading('3. Financial intuition, equations aur units')
    for title,body in g['concepts']:add('h3',title);add('p',body)
    heading('4. Actual recorded results: kya conclude kar sakte hain')
    for s in g['findings']:add('p',s)
    add('p','Neeche saved outputs jahan scientific notation ya rounded0 dikhate hain, original display precision preserve hai. Rounded0 exact mathematical zero ka proof nahi. NaN/None absent/undefined metric ho sakta hai; automatically zero assume nahi karna. Historical output text mein next milestone pending likha ho sakta hai; final Phase6 release separately complete hua tha.')
    heading('5. Notebook: har cell, har code line, saved result aur interpretation')
    add('p','PDF mein long code/table lines wrap ho sakti hain; indented > is a visual continuation marker, original Python code ka added operator nahi. Run/copy code from original notebook or full source, not the numbered PDF excerpt. Saved display ellipses are original pandas presentation limits; linked JSON/CSV holds full underlying evidence.')
    if not g['notebook']:
        add('p','Phase0 had no original notebook. Audit was source/config/test inspection plus a baseline execution. The audit report and baseline JSON below are its actual evidence. Source deep dive shows current read-only inspection/acceptance helpers for understanding the workflow, not code claimed to have existed during the original Phase0 audit.')
        baseline=load(ROOT/'artifacts/upgrade_phase0_2026-11-16/baseline.json')
        add('code',json.dumps(baseline,indent=2,ensure_ascii=False),language='json')
    else:
        p=ROOT/'notebooks'/g['notebook'];n=load(p);meta['notebook_sha256']=digest(p.read_bytes());previous=[]
        for index,c in enumerate(n['cells'],1):
            if c['cell_type']=='markdown':previous.append(''.join(c['source']));continue
            if c['cell_type']!='code':continue
            if g['cells'] is not None and index not in g['cells']:previous=[];continue
            src=''.join(c['source']);rows=annotate(src)
            note=NOTES[g['notebook'][:2]][index]
            title='Cell '+str(index)
            first=next((x for md in reversed(previous) for x in md.splitlines() if x.startswith('#')),None)
            if first:title+=': '+first.lstrip('# ').strip()
            add('h3',title)
            add('p','Cell ka kaam / result ka meaning: '+note)
            for md in previous:
                # Keep useful original commentary; original full notebook title does not become another cover.
                md=re.sub(r'(\[[^\]]*\]\()([^)]+)(\))',lambda match:match[1]+(match[2] if match[2].startswith(('http:','https:','#','mailto:')) else urljoin(BASE+'notebooks/'+g['notebook'],match[2]))+match[3],md)
                add('context',md)
            previous=[]
            add('code','\n'.join(f'{r["line"]:03d} | {r["code"]}' for r in rows),language='python')
            add('h4','Line-by-line explanation')
            for r in rows:
                if r['kind']=='spacing':continue
                add('line',r['explanation'],label='L'+str(r['line']).zfill(3))
            if any(r['kind']=='spacing' for r in rows):add('p','Blank numbered lines above: readability only; no calculation or state change.')
            cm={'cell':index,'execution_count':c.get('execution_count'),'source_sha256':digest(src.encode()),'lines':rows,'outputs':[]}
            outs=c.get('outputs',[])
            add('h4','Saved notebook outputs (not recomputed by this PDF build)')
            if not outs:add('p','Is cell ka saved visible output nahi; imports/controls/variables later cells ko state supply karte hain. No output does not mean no execution.')
            for j,o in enumerate(outs):
                if o['output_type']=='error':raise ValueError(f'Saved error in {p.name}:{index}')
                cm['outputs'].append({'index':j,'sha256':digest(json.dumps(o,sort_keys=True,ensure_ascii=False).encode())})
                data=o.get('data',{})
                if 'image/png' in data:
                    payload=data['image/png'];raw=base64.b64decode(''.join(payload) if isinstance(payload,list) else payload)
                    name=p.stem+f'_cell{index:02d}_output{j:02d}.png';a=ASSETS/name;a.write_bytes(raw)
                    meta['images'].append({'path':a.relative_to(ROOT).as_posix(),'sha256':digest(raw),'cell':index})
                    add('image',note,path=a,caption=f'{g["key"]} / cell{index} / original saved PNG')
                elif 'text' in o or 'text/plain' in data:
                    raw=o.get('text',data.get('text/plain',''));s=''.join(raw) if isinstance(raw,list) else raw
                    if not s.startswith(('<Figure','<IPython.core.display')):add('output',clean_output(s))
                    elif 'text/markdown' in data:add('context',''.join(data['text/markdown']))
                elif 'text/markdown' in data:add('context',''.join(data['text/markdown']))
            add('callout','Interpretation / interview mein bolne layak: '+note)
            meta['cells'].append(cm)
        add('p','Shared M1/M2 setup appears in both separate guides. Their union covers all code cells of the original combined notebook; deliberate shared-cell duplication makes each guide usable independently.') if g['key'] in ('M1','M2') else None
    heading('6. Important source functions: engine ke andar kya hota hai')
    add('p','Neeche selected complete function/class bodies frozen source revision se copied hain. Line numbers real source-file lines hain. Imports/helpers not in the excerpt remain available through the linked full file. Mechanical line explanation ko chapter ke financial equations and original function docstrings ke saath padho; a wrapper call itself independent numerical validation nahi hai.')
    for path,symbol in g['sources']:
        sb=source_block(path,symbol);meta['sources'].append(sb)
        add('h3',symbol)
        algorithm=STEPS.get(symbol)
        if symbol=='price' and 'black_scholes' in path:algorithm='Spot/dividend/rate inputs se forward F=S*exp((r-q)T) aur discount D=exp(-rT); common Black76 price helper use hota hai. Wrapper is not separate independent validator; underlying Black76 body below covered hai.'
        if symbol=='price' and 'black76' in path:algorithm='Discounted payoff bounds and zero-vol/expiry limits handle first; logforward/logstrike and standardnormal tails se stable call/put calculate. Parity uses D*(F-K); extreme tails avoid subtracting near-equal large numbers where possible.'
        if algorithm:add('callout','Algorithm ko samjho: '+algorithm)
        add('p','Source: ['+path+'#L'+str(sb['start'])+']('+BASE+path+'#L'+str(sb['start'])+'). Exact source lines '+str(sb['start'])+'-'+str(sb['end'])+'.')
        add('code','\n'.join(f'{r["line"]:04d} | {r["code"]}' for r in sb['lines']),language='python')
        for r in sb['lines']:
            if r['kind']!='spacing':add('line',r['explanation'],label='Source L'+str(r['line']))
    heading('7. Interview questions aur suggested answers')
    for i,(q,a) in enumerate(g['qa'],1):add('h3',str(i)+'. '+q);add('p',a)
    for q,a in [('Evidence kahan dikhaoge?','Notebook cell/output, exact source function and linked benchmark receipt dikhayenge. Current exact-SHA CI versus historical saved receipt distinction explain karenge.'),('Limitations kya hain?','Is guide ke assumptions, vintage, validation scope aur unsupported boundaries state karunga. A successful run ko live trading/lending approval nahi bolunga.')]:add('h3',q);add('p',a)
    heading('8. Khud implement karo: exercises aur answer checkpoints')
    for i,(q,a) in enumerate(g['exercises'],1):add('h3','Exercise '+str(i)+': '+q);add('p','Pehle khud solve karo. Checkpoint: '+a)
    add('p','Mastery check: bina notebook dekhe purpose explain karo; inputs/units identify karo; one critical formula derive karo; one line change ka expected effect predict karo; output se one valid conclusion aur one forbidden claim bolo. Suggested answers practice material hain, assessment of your personal readiness nahi.')
    heading('9. Reproduce, navigate aur evidence links')
    if g['notebook']:
        plot_count=sum(1 for cell in n['cells'] for item in cell.get('outputs',[]) if 'image/png' in item.get('data',{}))
        add('code','python scripts/execute_walkthrough.py --notebook '+g['notebook']+' --minimum-plots '+str(plot_count)+' --output-dir .tmp/learning-rerun-'+g['key'].lower(),language='text')
        add('p','Run from full repository in the pinned notebook environment. Choose a NEW output directory. Saved outputs may reflect older package versions; exact historical artifacts remain untouched. Do not overwrite source notebooks to complete this reading guide.')
    for path in g['references']:
        if not (ROOT/path).is_file():raise ValueError('Missing reference '+path)
        add('p','['+path+']('+BASE+path+')')
    add('p','[Phase6 frozen release](https://github.com/abhishekstats2001/fixed-income-platform/releases/tag/upgrade-phase6-2026-11-17) | [Overall limitations]('+BASE+'docs/upgrade_limitations.md). Repository links require access to your private GitHub account. PDF opens as a document; HTML must be downloaded/opened locally if GitHub shows source.')
    add('p','Personal local project paths in displayed runtime output are replaced with <PROJECT_ROOT>; numerical values, captured warnings and original display ellipses are retained. Original output-object hashes in the companion manifest identify the unchanged notebook output. Reading material uses public/synthetic project data only.')
    return blocks,meta


def inline(s):
    s=html.escape(s)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'<a href="\2" color="#12628d">\1</a>',s)
    s=re.sub(r'`([^`]+)`',r'<font name="GuideMono">\1</font>',s)
    s=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',s)
    return s


def render_pdf(blocks,path,key):
    import matplotlib
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak,Preformatted,KeepTogether
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.colors import HexColor
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    font=Path(matplotlib.get_data_path())/'fonts/ttf'
    for name,file in [('Guide','DejaVuSans.ttf'),('GuideBold','DejaVuSans-Bold.ttf'),('GuideMono','DejaVuSansMono.ttf')]:
        if name not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(name,str(font/file)))
    pdfmetrics.registerFontFamily('Guide',normal='Guide',bold='GuideBold',italic='Guide',boldItalic='GuideBold')
    styles=getSampleStyleSheet()
    for name in ('h1','h2','h3','h4'):styles.byAlias.pop(name,None)
    styles.add(ParagraphStyle('BodyGuide',fontName='Guide',fontSize=9.1,leading=13.4,spaceAfter=7,splitLongWords=True))
    styles.add(ParagraphStyle('LineGuide',parent=styles['BodyGuide'],fontSize=8.4,leading=12,spaceAfter=5,leftIndent=42,firstLineIndent=-42))
    styles.add(ParagraphStyle('ContextGuide',parent=styles['BodyGuide'],fontSize=8.6,leading=12,textColor=HexColor('#475569'),leftIndent=10))
    styles.add(ParagraphStyle('BoxGuide',parent=styles['BodyGuide'],backColor=HexColor('#e9f3f6'),borderPadding=8,spaceBefore=9,spaceAfter=11))
    for k,size in [('h1',23),('h2',15),('h3',11.5),('h4',10)]:styles.add(ParagraphStyle(k,fontName='GuideBold',fontSize=size,leading=size*1.35,spaceBefore=15,spaceAfter=8,keepWithNext=True,textColor=HexColor('#133e58')))
    class GuideDoc(SimpleDocTemplate):
        def afterFlowable(self,f):
            if isinstance(f,Paragraph) and f.style.name in ('h1','h2','h3'):
                name='heading'+str(self.seq.nextf('heading'));self.canv.bookmarkPage(name)
                level={'h1':0,'h2':1,'h3':2}[f.style.name]
                self.canv.addOutlineEntry(f.getPlainText(),name,level=level,closed=level>0)
    def page(canvas,doc):
        canvas.setFont('Guide',8);canvas.setFillColor(HexColor('#526579'))
        canvas.drawString(40,A4[1]-24,'FIXED INCOME | '+key+' | Learning companion')
        canvas.drawString(40,23,'Research evidence | '+DATE+' | source '+SOURCE_REVISION[:7])
        canvas.drawRightString(A4[0]-40,23,str(doc.page))
    doc=GuideDoc(str(path),pagesize=A4,rightMargin=40,leftMargin=40,topMargin=42,bottomMargin=42,
        title=blocks[0]['text'],author='Fixed Income Platform - source-backed learning edition')
    flow=[];width=A4[0]-80
    for b in blocks:
        k=b['kind'];s=b['text']
        if k in ('h1','h2','h3','h4'):
            if k=='h2' and s.startswith(('5.','6.','7.')):flow.append(PageBreak())
            flow.append(Paragraph(inline(s),styles[k]))
        elif k in ('p','callout','line'):
            if k=='line':s='**'+b['label']+'**  '+s
            flow.append(Paragraph(inline(s),styles['LineGuide' if k=='line' else 'BoxGuide' if k=='callout' else 'BodyGuide']))
        elif k=='context':
            for para in s.split('\n\n'):
                para=re.sub(r'^#{1,6}\s*','',para,flags=re.M)
                flow.append(Paragraph(inline(para).replace('\n','<br/>'),styles['ContextGuide']))
        elif k in ('code','output'):
            # Wide tables wrap visibly; original source remains exact in HTML/Markdown/manifest.
            wrapped=[]
            for line in s.expandtabs(4).splitlines():
                parts=textwrap.wrap(line,110,replace_whitespace=False,drop_whitespace=False,break_long_words=True,break_on_hyphens=False) or ['']
                wrapped.extend([parts[0]]+['      > '+x for x in parts[1:]])
            for start in range(0,len(wrapped),32):
                text='\n'.join(wrapped[start:start+32])
                flow.append(Preformatted(text,ParagraphStyle('CodeGuide',fontName='GuideMono',fontSize=7.1,leading=9.5,backColor=HexColor('#f1f5f9'),spaceAfter=7),maxLineLength=125))
        elif k=='image':
            im=Image(str(b['path']));ratio=min(width/im.imageWidth,340/im.imageHeight)
            im.drawWidth=im.imageWidth*ratio;im.drawHeight=im.imageHeight*ratio
            flow.append(im);flow.append(Paragraph(inline(b['caption']),styles['ContextGuide']))
    doc.build(flow,onFirstPage=page,onLaterPages=page)


def render_markdown(blocks,path):
    out=[]
    for b in blocks:
        k=b['kind'];s=b['text']
        if k.startswith('h') and len(k)==2:out.append('#'*int(k[1])+' '+s)
        elif k=='line':out.append('**'+b['label']+':** '+s)
        elif k in ('p','context'):out.append(s)
        elif k=='callout':out.append('> '+s)
        elif k in ('code','output'):out.append('```'+b.get('language','text')+'\n'+s.rstrip()+'\n```')
        elif k=='image':out.append('!['+b['caption']+'](assets/'+b['path'].name+')')
    path.write_text('\n'.join(line.rstrip() for line in '\n\n'.join(out).splitlines())+'\n',encoding='utf-8')


def render_html(md,path):
    from markdown_it import MarkdownIt
    text=md.read_text(encoding='utf-8')
    body=MarkdownIt('commonmark').enable('table').render(text)
    for a in ASSETS.glob('*.png'):
        name='assets/'+a.name
        if name in body:body=body.replace(name,'data:image/png;base64,'+base64.b64encode(a.read_bytes()).decode())
    css='body{font:16px/1.7 system-ui;max-width:1080px;margin:30px auto;padding:0 24px;color:#163044}h1,h2,h3{line-height:1.3}h2{border-bottom:2px solid #a9c6d5;padding:20px 0 8px}pre{padding:16px;background:#f1f5f9;overflow:auto;font:13px/1.5 Consolas,monospace}code{overflow-wrap:anywhere}img{max-width:100%;height:auto}blockquote{background:#e9f3f6;border-left:4px solid #287a9d;padding:10px 20px;margin:20px 0}a{color:#12628d}table{border-collapse:collapse}td,th{border:1px solid #ccd6df;padding:7px}@media print{pre{white-space:pre-wrap}h2,h3{break-after:avoid}img{max-height:65vh;object-fit:contain}}'
    path.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(md.stem)+'</title><style>'+css+'</style><main>'+body+'</main></html>',encoding='utf-8')


def build(only=None):
    ASSETS.mkdir(parents=True,exist_ok=True)
    ordered=sorted(GUIDES,key=lambda g:(0,int(g['key'][1:])) if g['key'].startswith('M') else (1,int(g['key'][1:])))
    manifest={'edition_date':DATE,'financial_source_revision':SOURCE_REVISION,'scope':COMMON_SCOPE,'guides':[],'notebooks':{},'source_files':{}}
    # Only read docs authored at the explicit source revision. Notebook byte equality protects saved evidence.
    for g in ordered:
        if only and g['key'] not in only:continue
        blocks,meta=contents(g);stem=slug(g)
        md=DOCS/(stem+'.md');pdf=ROOT/'notebooks'/(stem+'.pdf');htm=ROOT/'notebooks'/(stem+'.html')
        render_markdown(blocks,md);render_html(md,htm);render_pdf(blocks,pdf,g['key'])
        meta.update(pdf=pdf.relative_to(ROOT).as_posix(),html=htm.relative_to(ROOT).as_posix(),markdown=md.relative_to(ROOT).as_posix())
        meta['deliverable_sha256']={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in (pdf,htm,md)}
        for source in meta['sources']:manifest['source_files'][source['path']]=source['text_sha256_lf']
        if g['notebook']:manifest['notebooks']['notebooks/'+g['notebook']]=meta['notebook_sha256']
        manifest['guides'].append(meta)
        print(json.dumps({'guide':g['key'],'code_cells':len(meta['cells']),'source_excerpts':len(meta['sources']),'images':len(meta['images']),'pdf_bytes':pdf.stat().st_size}),flush=True)
    target=DOCS/('manifest.json' if not only else 'preview_manifest.json')
    target.write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--only',nargs='+');args=parser.parse_args();build(args.only)
