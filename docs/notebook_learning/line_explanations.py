"""Syntax-aware line explanations for the frozen notebook/source teaching edition.

Financial intent is supplied by authored guide/cell notes. This module resolves
actual Python syntax; it never executes notebook text or fabricates results.
"""
import ast
import re

CALLS = {
 'Path':'filesystem path object banata hai; file read/write tabhi hota hai jab explicit method call ho',
 'Path.cwd':'current notebook/process directory leta hai',
 'date.fromisoformat':'ISO YYYY-MM-DD string ko date object mein parse karta hai',
 'pd.to_datetime':'date values ko pandas datetime axis/filter ke liye convert karta hai',
 'pd.DataFrame':'records/columns ko labelled two-dimensional table mein organise karta hai',
 'pd.Series':'one-dimensional labelled data banata hai',
 'pd.read_csv':'saved CSV ko read karta hai; is call se model fit ya live download nahi hota',
 'json.loads':'JSON text/bytes ko Python dict/list/scalars mein decode karta hai',
 'json.dumps':'Python object ko readable JSON text mein serialise karta hai',
 'hashlib.sha256':'exact input bytes ka SHA256 digest object calculate karta hai',
 'np.array':'values ko numerical array banata hai', 'np.asarray':'input ko numerical array view/copy mein convert karta hai',
 'np.linspace':'start se end tak evenly spaced experiment grid banata hai',
 'np.arange':'specified numerical/index sequence banata hai',
 'np.sqrt':'square root leta hai; variance se standard-deviation units mein aane ke liye use hota hai',
 'np.log':'natural logarithm calculate karta hai', 'np.exp':'exponential calculate karta hai',
 'np.maximum':'element-wise larger value choose karta hai; payoff floor/display floor ka purpose context se dekho',
 'np.isfinite':'NaN/infinity ke against validity mask banata hai', 'np.isclose':'floating values tolerance ke andar compare karta hai',
 'np.zeros':'zero-filled array banata hai', 'np.ones':'one-filled array banata hai', 'np.eye':'identity matrix banata hai',
 'np.linalg.norm':'vector magnitude calculate karta hai',
 'plt.subplots':'figure aur axes objects banata hai; numerical model result nahi badalta',
 'plt.show':'prepared figure notebook output mein display karta hai',
 'plt.tight_layout':'labels overlap kam karne ke liye layout adjust karta hai',
 'plt.style.use':'plot appearance preset set karta hai',
 'display':'already computed object ko notebook output mein render karta hai',
 'print':'values/message stdout mein dikhata hai; printing independent verification nahi',
 'len':'items/rows ki count leta hai', 'range':'loop index sequence deta hai',
 'enumerate':'items ke saath position index deta hai', 'zip':'corresponding items ko pair karta hai; shortest input par rukta hai',
 'float':'scalar ko floating-point number mein convert karta hai', 'int':'integer conversion karta hai',
 'str':'text representation banata hai', 'set':'unique values ka set banata hai',
 'list':'iterable ko list banata hai', 'dict':'dictionary banata/copy karta hai',
 'sum':'terms add karta hai', 'abs':'absolute magnitude leta hai', 'max':'maximum leta hai', 'min':'minimum leta hai',
 'all':'har supplied condition true hai ya nahi check karta hai', 'any':'kam-se-kam ek condition true hai ya nahi check karta hai',
 'sorted':'declared key/order ke according sequence sort karta hai',
 'next':'generator ka pehla matching item leta hai; default na ho aur match absent ho toh StopIteration',
 'asdict':'dataclass fields ko dictionary banata hai', 'replace':'existing dataclass ki specified fields badal kar new instance banata hai',
 'read_json':'project-relative saved JSON evidence read/decode karta hai',
 'load_curve_inputs':'selected historical version, quality aur ten tenors validate karke dated par inputs load karta hai',
 'bootstrap_par':'assumed coupon grid par sequential par equations se discount factors nikalta hai',
 'comparison':'linear/cubic/NS/NSS curves aur fit diagnostics calculate karta hai',
 'quote_price':'dated Treasury quote conventions ke under clean/dirty/accrued calculate karta hai',
 'price_bond':'entitled future cash flows ko settlement-relative curve discount factors se value karta hai',
 'price_from_yield':'specified compounding/day-count YTM se cash flows discount karta hai',
 'yield_to_maturity':'clean price reproduce karne wala yield numerical root solve karta hai',
 'price_swap':'projected floating and fixed leg PV aur payer NPV/fair coupon calculate karta hai',
 'price_request':'validated request se curve/instrument pricing service dispatch karta hai',
 'risk_request':'validated bond/portfolio risk request execute karke sensitivities/scenarios deta hai',
 'yield_risk':'analytical yield derivatives aur finite-bump comparison calculate karta hai',
 'market_request':'lagged history se VaR/ES, stress and backtest study calculate karta hai',
 'statistics_request':'chronological statistical model study/diagnostics and result tables calculate karta hai',
 'ml_request':'declared ML candidates, split selection and diagnostic tables run karta hai; config vintage matter karta hai',
 'make_features':'forecast-origin available history se lagged predictors aur next-target metadata banata hai',
 'load_data':'configuration ke declared data/feature contract ko load karta hai; module import determines exact implementation',
 'validation_request':'model cards, numerical challenge, residual/drift evidence aur disposition banata hai',
 'study_request':'exception policy ko public history aur separately synthetic fixtures par run karta hai',
 'detect':'lagged threshold rules se investigation candidates aur metrics banata hai',
 'initialize':'disposable/current supplied ledger schema initialise karta hai',
 'import_run':'run/case evidence idempotently ledger mein imports karta hai',
 'review':'expected-version checked investigation action append karta hai',
 'export_ledger':'event-chain integrity verify karke ledger snapshot deta hai',
 'make_engine':'configured SQLAlchemy database connection engine banata hai',
 'study':'synthetic credit modelling/evaluation pipeline execute karta hai',
 'loss_components':'PD-related financial exposures ke liye LGD/CCF/EAD terms calculate karta hai',
 'roc_curve':'observed labels aur scores se threshold-wise false/true positive rates calculate karta hai',
 'precision_recall_curve':'labels/scores se threshold-wise precision and recall calculate karta hai',
 'models':'validated short-rate configuration se Vasicek/CIR/Hull-White objects construct karta hai',
 'perf_counter':'elapsed runtime measurement ke liye monotonic counter leta hai',
 'bs':'Black-Scholes European option price calculate karta hai (notebook import alias)',
 'bg':'Black-Scholes analytical price sensitivities calculate karta hai (notebook alias)',
 'implied_volatility_bs':'price bounds/bracket validate karke Black-Scholes implied volatility solve karta hai',
 'example_market':'explicit synthetic positions/curves/model objects construct karta hai',
 'CurveRevaluationPricer':'cash and supported rate-option portfolio ko curve/volatility-factor repricing adapter deta hai',
 'TemporaryDirectory':'isolated temporary folder context banata hai; exit par owned files cleanup',
 'TestClient':'FastAPI app ko in-process request exercise ke liye client banata hai',
 'create_app':'supplied Platform aur explicit auth settings se API app construct karta hai',
 'Platform':'project root aur isolated runtime state ke saath application facade banata hai',
 'promote':'sirf declared validation folds par pooled gain/consistency/deterioration gates apply karta hai',
 'build_snapshot':'registry, archived evidence and documentation inventory ka source-backed snapshot banata hai',
 'run_demo':'independent numerical teaching calculations aur12 demo checks run karta hai',
 'quad':'given function ka adaptive numerical definite integral compute karta hai; tuple result[0] integral estimate hai',
 'Vasicek':'declared kappa/theta/sigma/measure ka Gaussian mean-reverting model banata hai',
 'CIR':'nonnegative square-root short-rate model banata hai',
 'HullWhite':'initial-curve-aware one-factor Gaussian model banata hai',
 'VolatilitySurface':'declared expiry/strike quotes par research total-variance interpolator banata hai',
 'build_folds':'label maturity and calibration/evaluation boundaries ke against chronological fold indices banata hai',
}
METHODS = {
 'read_text':'file ko text read karta hai', 'read_bytes':'file ke unchanged raw bytes read karta hai',
 'exists':'path existence check karta hai', 'is_file':'regular file check karta hai', 'is_dir':'directory check karta hai',
 'resolve':'absolute normalized filesystem location nikalta hai', 'is_relative_to':'path given root ke andar hai ya nahi check karta hai',
 'hexdigest':'digest ka hexadecimal text deta hai', 'insert':'specified index par item insert karta hai',
 'set_option':'table display setting configure karta hai', 'update':'named entries supplied values se update karta hai',
 'plot':'x/y values plot karta hai; labels/units supplied arguments mein hain',
 'bar':'categorical/numeric heights ka vertical bar chart banata hai', 'barh':'horizontal bar chart banata hai',
 'errorbar':'point estimate ke around supplied error widths plot karta hai; interval definition guide mein dekho',
 'fill_between':'two curves/bounds ke beech shaded region banata hai', 'axhspan':'specified horizontal band shade karta hai',
 'axvspan':'specified time/x band shade karta hai', 'axhline':'horizontal benchmark/threshold line draw karta hai',
 'axvline':'vertical benchmark/threshold line draw karta hai', 'hist':'sample distribution histogram banata hai',
 'scatter':'paired values ke points draw karta hai', 'imshow':'matrix ko colour-coded image/heatmap banata hai',
 'pcolormesh':'strike/expiry grid values ka coloured mesh banata hai', 'loglog':'both axes log-scale par values plot karta hai',
 'stem':'lag/correlation values ke discrete stems plot karta hai', 'text':'plot ke chosen coordinates par annotation deta hai',
 'colorbar':'colour scale ki value legend add karta hai', 'legend':'series labels show karta hai',
 'set':'axes properties (title/units/ranges) set karta hai, ya set intersection object context mein alag ho sakta hai',
 'set_title':'plot title set karta hai', 'set_xlabel':'x-axis label/units set karta hai', 'set_ylabel':'y-axis label/units set karta hai',
 'set_xticks':'x tick locations and optional labels set karta hai', 'set_yticks':'y tick locations and optional labels set karta hai',
 'set_xscale':'x-axis scale set karta hai', 'set_yscale':'y-axis scale set karta hai',
 'tick_params':'tick label rotation/appearance set karta hai', 'tight_layout':'figure spacing adjust karta hai',
 'autofmt_xdate':'date-axis labels readable rotate karta hai', 'suptitle':'whole figure title set karta hai',
 'head':'first requested rows inspect karta hai', 'tail':'last requested rows inspect karta hai',
 'copy':'separate data copy banata hai so subsequent display edits parent ko alter na karein',
 'set_index':'chosen column ko row index banata hai', 'reset_index':'index ko reset/column banata hai',
 'pivot':'unique index/column pairs ko wide table banata hai; duplicates par error possible',
 'groupby':'same key wale rows group karta hai; aggregation abhi subsequent method se hoti hai',
 'sort_values':'specified value(s) ke according rows order karta hai', 'sort_index':'index order sort karta hai',
 'sum':'selected entries add/count karta hai; boolean sum True count hota hai', 'mean':'arithmetic average leta hai',
 'std':'sample standard deviation given ddof ke saath calculate karta hai', 'max':'maximum value leta hai', 'min':'minimum value leta hai',
 'round':'display/numerical values round karta hai; is line ke assigned result ka scope dekho',
 'notna':'nonmissing entries ka boolean mask banata hai', 'isna':'missing entries ka mask banata hai',
 'duplicated':'repeated row keys identify karta hai', 'drop_duplicates':'declared keys ke duplicate rows remove karta hai',
 'dropna':'specified missing rows/columns remove karta hai; original raw data tabhi changes jab explicit mutation ho',
 'eq':'element-wise equality mask banata hai', 'isin':'allowed values ki membership mask banata hai',
 'astype':'requested dtype mein convert karta hai', 'query':'expression se table rows filter karta hai; @name local variable ko reference karta hai',
 'rename':'index/column display labels change karta hai', 'rename_axis':'index/axis label change karta hai',
 'reindex':'specified order/index align karta hai; absent entries missing ho sakti hain',
 'agg':'groups/columns ko explicitly named statistics se summarize karta hai',
 'tolist':'array/series ko Python list banata hai', 'to_numpy':'labelled data ko numeric array deta hai',
 'to_dict':'table/series ko dictionary/records mein convert karta hai', 'to_frame':'series ko one-column table banata hai',
 'items':'mapping ke key/value pairs iterate karta hai', 'values':'mapping values iterate karta hai',
 'append':'one item list mein add karta hai', 'extend':'iterable ke items list mein add karta hai',
 'get':'mapping key optional default ke saath read karta hai; HTTP client par GET request hoti hai',
 'post':'in-process API endpoint ko specified request body bhejta hai',
 'json':'HTTP response body JSON decode karta hai', 'dispose':'SQL engine connection resources release karta hai',
 'cashflows':'instrument schedule se coupon/principal cash flows construct karta hai',
 'discount':'maturity ka model/curve discount factor calculate karta hai',
 'zero_rate':'continuous zero yield calculate karta hai', 'par_yield':'synthetic bond ko par price karne wala coupon rate calculate karta hai',
 'forward_rate':'two maturities ke discount ratio se implied continuous forward rate calculate karta hai',
 'simulate':'supplied initial state, grid, paths and seed se short-rate paths/discount integrals simulate karta hai',
 'moments':'conditional rate mean/variance deta hai', 'shift':'Hull-White deterministic initial-curve shift evaluate karta hai',
 'bond':'given state/time/maturity ka analytical zero-coupon bond price deta hai',
 'pnl':'scenario values minus frozen base values, position-wise return karta hai',
 'diagnostics':'surface inequalities/shape checks ka report banata hai',
 'model_runs':'application persisted model-run service access karta hai', 'close_model_runs':'owned run-store resources close karta hai',
}

def code(node):
    return ast.unparse(node)

def call_meaning(node):
    name=code(node.func)
    if name in CALLS:return f'{name}: {CALLS[name]}'
    last=name.rsplit('.',1)[-1]
    if last in METHODS:return f'{name}: {METHODS[last]}'
    if name.startswith(('math.','np.','norm.','special.')):return f'{name} numerical operation evaluate karta hai; inputs {", ".join(code(a) for a in node.args)} hain'
    return f'{name} ko supplied positional/keyword arguments deta hai; return value is statement mein use hota hai. Function ki financial role source deep dive/cell context mein dekho'

OPS={ast.Add:'add',ast.Sub:'subtract',ast.Mult:'multiply',ast.Div:'divide',ast.Pow:'power',ast.MatMult:'matrix/dot product',ast.BitAnd:'element-wise AND',ast.BitOr:'element-wise OR',ast.Mod:'remainder',ast.FloorDiv:'integer-floor division'}

def expr(node,depth=0):
    if isinstance(node,ast.Call):return call_meaning(node)
    if isinstance(node,ast.BinOp):return f'{code(node.left)} aur {code(node.right)} par {OPS.get(type(node.op),type(node.op).__name__)} operation; parentheses/array broadcasting result ki shape aur units determine karte hain'
    if isinstance(node,ast.Subscript):return f'{code(node.value)} se index/key/mask [{code(node.slice)}] select karta hai; parent object ko yahan change nahi karta'
    if isinstance(node,(ast.ListComp,ast.DictComp,ast.SetComp,ast.GeneratorExp)):
        loops='; '.join(f'{code(g.target)} ko {code(g.iter)} se iterate'+(' aur '+', '.join(code(x) for x in g.ifs)+' filter' if g.ifs else '') for g in node.generators)
        return f'Comprehension: {loops}; har retained item se '+(f'{code(node.key)}: {code(node.value)} mapping entry' if isinstance(node,ast.DictComp) else code(node.elt))+' banata hai'
    if isinstance(node,ast.Dict):return 'Named fields ka dictionary banata hai: '+', '.join(code(k) if k else '**expanded mapping' for k in node.keys)
    if isinstance(node,(ast.List,ast.Tuple,ast.Set)):return 'Ordered values/grouping '+code(node)+' construct karta hai' if not isinstance(node,ast.Set) else 'Unique-value set '+code(node)+' construct karta hai'
    if isinstance(node,ast.IfExp):return f'{code(node.test)} true ho toh {code(node.body)}, otherwise {code(node.orelse)} choose karta hai'
    if isinstance(node,ast.Compare):return f'Comparison {code(node)} ka boolean/mask result calculate karta hai'
    if isinstance(node,ast.Lambda):return f'Anonymous function define karta hai: {code(node.args)} -> {code(node.body)}; call hone par body evaluate hogi'
    if isinstance(node,ast.JoinedStr):return 'f-string mein braces ke expressions substitute karke labelled message/path banata hai; formatting calculation precision ko tabhi badalti hai jab value overwrite ho'
    if isinstance(node,ast.UnaryOp):return f'{code(node)} unary operation; ~ boolean mask invert, - sign reverse, not logical negation hota hai'
    if isinstance(node,ast.BoolOp):return f'{code(node)} logical conditions combine karta hai; and/or short-circuit scalar logic hai'
    if isinstance(node,ast.Attribute):return f'{code(node.value)} ka attribute {node.attr} read karta hai'
    if isinstance(node,ast.Constant):return f'literal value {code(node)} set/use karta hai; iski units aur role controls/cell context mein defined hain'
    if isinstance(node,ast.Name):return f'existing variable {node.id} ki value reuse karta hai; new model fitting imply nahi hoti'
    return f'Python expression {code(node)} evaluate karta hai'


def statement(node):
    if isinstance(node,(ast.Import,ast.ImportFrom)):
        mods=', '.join(a.name+(f' as {a.asname}' if a.asname else '') for a in node.names)
        return (f'{node.module} se ' if isinstance(node,ast.ImportFrom) else '')+mods+' import karta hai; names calculation/table/plot ya source engine access ke liye available hote hain'
    if isinstance(node,(ast.Assign,ast.AnnAssign)):
        targets=', '.join(code(t) for t in node.targets) if isinstance(node,ast.Assign) else code(node.target)
        return f'{targets} mein result store karta hai: '+(expr(node.value) if node.value else 'type annotation only; value assignment nahi')
    if isinstance(node,ast.AugAssign):return f'{code(node.target)} ko existing value aur {code(node.value)} ke {OPS.get(type(node.op),type(node.op).__name__)} se update karta hai'
    if isinstance(node,ast.Expr):return expr(node.value)
    if isinstance(node,ast.Assert):return f'Condition {code(node.test)} true hona required hai; false par AssertionError se cell/check stop hota hai'+(f'. Message: {code(node.msg)}' if node.msg else '')
    if isinstance(node,ast.If):return f'Condition {code(node.test)} true ho toh indented branch execute; otherwise else/next statement'
    if isinstance(node,(ast.For,ast.AsyncFor)):return f'Har {code(node.iter)} item ko {code(node.target)} assign karke indented body repeat karta hai'
    if isinstance(node,ast.While):return f'Jab tak {code(node.test)} true hai body repeat; bounds/exit condition source mein inspect karo'
    if isinstance(node,ast.Return):return 'Caller ko return deta hai: '+(expr(node.value) if node.value else 'None')
    if isinstance(node,ast.Raise):return f'{code(node.exc) if node.exc else "current exception"} raise karke invalid/failed state explicitly signal karta hai; silent successful fallback nahi'
    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)):return f'Function {node.name}({code(node.args)}) define karta hai; indented body abhi execute nahi, call par chalegi'
    if isinstance(node,ast.ClassDef):return f'Class {node.name} define karta hai; methods/validated fields neeche hain'
    if isinstance(node,ast.With):return 'Context-managed resource: '+', '.join(code(x.context_expr)+(f' as {code(x.optional_vars)}' if x.optional_vars else '') for x in node.items)+'; exit/error par context cleanup semantics apply'
    if isinstance(node,ast.Try):return 'Guarded try block start; except handles declared failures, finally resource cleanup path execute hota hai'
    if isinstance(node,ast.ExceptHandler):return f'{code(node.type) if node.type else "exception"} handler; error ko stated recovery/rethrow path deta hai'
    if isinstance(node,ast.Continue):return 'Current loop iteration ke remaining statements skip; next item par jaata hai'
    if isinstance(node,ast.Break):return 'Innermost loop terminate karta hai'
    if isinstance(node,ast.Pass):return 'Explicit no-op; syntax block ke liye placeholder, numerical calculation nahi'
    return 'Statement: '+code(node)


def annotate(source,start_line=1):
    lines=source.splitlines();clean='\n'.join('pass' if x.lstrip().startswith('%') else x for x in lines)
    tree=ast.parse(clean)
    nodes=list(ast.walk(tree));out=[]
    for i,line in enumerate(lines,1):
        s=line.strip();reason='';kind='syntax'
        if not s:reason='Blank line: readability separation; Python calculation execute nahi hoti';kind='spacing'
        elif s.startswith('#'):reason='Comment: '+s[1:].strip()+'. Yeh explanation hai, executable statement nahi';kind='comment'
        elif s.startswith('%'):reason='Jupyter magic: figures ko notebook ke andar render karne ka backend set karta hai';kind='magic'
        elif s.startswith('@'):reason='Decorator next class/function ki behavior/metadata configure karta hai: '+s
        elif s in ('else:','finally:','try:'):reason={'else:':'Previous condition false hone par yeh branch; enclosed function/loop context dekho','finally:':'Success ya failure dono par cleanup body execute hogi','try:':'Potentially failing work ko exception-handling block mein start karta hai'}[s]
        else:
            starts=[n for n in nodes if isinstance(n,(ast.stmt,ast.ExceptHandler)) and getattr(n,'lineno',0)==i]
            starts.sort(key=lambda n:getattr(n,'col_offset',0))
            # Same physical line may contain semicolon-separated or inline body statements.
            if starts:reason='; '.join(statement(n) for n in starts)
            else:
                kws=[n for n in nodes if isinstance(n,ast.keyword) and getattr(n,'lineno',0)==i]
                if kws:reason='; '.join(f'Argument {n.arg or "**mapping"}: '+expr(n.value) for n in kws)
                else:
                    expressions=[n for n in nodes if isinstance(n,ast.expr) and getattr(n,'lineno',0)==i]
                    expressions.sort(key=lambda n:(getattr(n,'end_lineno',i)-i,getattr(n,'end_col_offset',0)-getattr(n,'col_offset',0)),reverse=True)
                    if expressions:reason=expr(expressions[0])+'; previous multiline statement ka continued part'
                    else:
                        enclosing=[n for n in nodes if isinstance(n,ast.stmt) and getattr(n,'lineno',0)<i<=getattr(n,'end_lineno',0)]
                        enclosing.sort(key=lambda n:n.end_lineno-n.lineno)
                        if not enclosing:raise ValueError(f'No explanation for line {i}: {line}')
                        owner=enclosing[0];reason=f'Line {start_line+owner.lineno-1} ke '+type(owner).__name__+' statement ki syntax/argument continuation close ya extend karta hai; independently new computation nahi'
                        kind='continuation'
        out.append({'line':start_line+i-1,'code':line,'explanation':reason,'kind':kind})
    return out
