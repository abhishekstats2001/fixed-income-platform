"""Versioned research model cards, findings and explicit approval boundaries."""
import hashlib,json

REQUIRED=('model_id','version','objective','conceptual_framework','mathematical_assumptions',
          'data_selection','feature_engineering','parameter_estimation','calibration','implementation',
          'outputs','intended_use','prohibited_use','limitations','development_role','validation_role')


def validate_cards(cards):
    ids=set()
    for card in cards:
        if any(k not in card or not card[k] for k in REQUIRED):raise ValueError('Incomplete development card')
        if card['model_id'] in ids:raise ValueError('Duplicate model identifier')
        if card['development_role']==card['validation_role']:raise ValueError('Development and validation roles must be distinguished')
        ids.add(card['model_id'])
    if not ids:raise ValueError('Empty registry')


def finding(model_id,category,severity,description,evidence,recommendation):
    if severity not in ('critical','high','medium','low') or not evidence or not recommendation:raise ValueError('Invalid finding')
    identity=hashlib.sha256((model_id+'|'+category+'|'+description).encode()).hexdigest()[:12]
    return {'finding_id':'M8-'+identity,'model_id':model_id,'category':category,'severity':severity,
            'status':'recorded_research_restriction','description':description,'evidence':evidence,
            'recommendation':recommendation,'owner_role':'model research owner',
            'human_independent_signoff':False,'closure':'Not automatically closed by a passing software test.'}


def decision(checks,findings):
    if not checks or any(c['status'] not in ('pass','fail') for c in checks):raise ValueError('Explicit nonempty check results required')
    failed=any(c['status']=='fail' for c in checks)
    return {'technical_checks':'failed' if failed else 'passed',
            'research_disposition':'blocked_numerical_review' if failed else 'research_only_with_restrictions',
            'material_findings':sum(f['severity'] in ('critical','high') for f in findings),
            'live_approved':False,'organizational_independence':'not_established',
            'reason':'Separate reference code provides technical challenge. The same project/developer supplies both roles; no external independent validator or human approval is claimed.'}


def render_report(report):
    lines=['# Model validation report - M8','',
           'Execution status: '+report['status']+'. Research disposition: '+report['decision']['research_disposition']+'.',
           '',report['decision']['reason'],'','## Model purpose and development records','']
    for card in report['registry']:
        lines += ['### '+card['model_id'],'']
        for key in REQUIRED[2:]:lines.append('- **'+key.replace('_',' ').title()+':** '+str(card[key]))
        lines.append('')
    lines += ['## Testing methodology','',report['validation_protocol'],'',
              '## Numerical verification','', '| Check | Error | Tolerance | Status |','|---|---:|---:|---|']
    for c in report['checks']:lines.append(f"| {c['check']} | {c['error']:.6g} | {c['tolerance']:.6g} | {c['status']} |")
    lines += ['','## Validation findings and recommendations','']
    for f in report['findings']:
        lines += [f"- **{f['finding_id']} / {f['severity']} / {f['model_id']}**: {f['description']}",
                  '  Evidence: '+f['evidence']+'. Recommendation: '+f['recommendation']]
    lines += ['','## Monitoring','',
              f"{len(report['monitoring'])} model/month records; thresholds and detailed signals are in monitoring.csv and report.json.",
              'Monitoring is a historical replay, not a live alert delivery service. Insufficient-data windows are explicit.',
              '', '## Limitations','']
    lines += ['- '+s for s in report['limitations']]
    return '\n'.join(lines)+'\n'
