"""Validation-selected forecasting and diagnostic explanation; no test retuning."""
import numpy as np
from fi_platform.timeseries.models import fit_arima, predict_arima, fit_garch, predict_garch, variance_baseline
from .models import SPECS, SEED, fit_model, predict, scores, tree_shap

METRICS = {'mean': 'rmse_bp', 'direction': 'log_loss', 'variance': 'qlike'}


def segment(training, evaluation, stage):
    if stage not in ('validation', 'test') or training.source_indices[-1]+1 != evaluation.source_indices[0]:
        raise ValueError('Ordered adjacent chronological segments required')
    if training.dates[-1] >= evaluation.dates[0] or any(a >= b for a,b in zip(evaluation.origin_dates,evaluation.dates)):
        raise ValueError('Forecast information must precede target')
    x, y = training.features, training.changes; future = evaluation.changes
    rows = []; comparison = []; fitted = {}; metadata = []

    def record(category, name, values, train_values=None):
        comparison.append({'stage': stage, 'category': category, 'model': name,
                           **scores(category, future, values)})
        if train_values is not None:
            metric = METRICS[category]
            comparison[-1]['in_sample_'+metric] = scores(category, y, train_values)[metric]
        for day, origin, actual, value in zip(evaluation.dates, evaluation.origin_dates, future, values):
            rows.append({'stage': stage, 'category': category, 'model': name,
                         'target_date': str(day), 'forecast_origin': str(origin),
                         'parameter_training_end': str(training.dates[-1]),
                         'actual_change_bp': float(actual), 'forecast': float(value),
                         'forecast_units': {'mean':'bp','direction':'probability','variance':'bp^2'}[category]})

    record('mean', 'zero_change', np.zeros(len(future)))
    record('direction', 'training_up_rate', np.full(len(future), np.mean(y>0)))
    record('variance', 'constant_variance', variance_baseline(y,future,'constant'))
    record('variance', 'rolling60', variance_baseline(y,future,'rolling',60))
    ar, ar_meta = fit_arima(y, (1,0,0)); record('mean','AR1',predict_arima(ar,y,future)[0])
    garch, garch_meta = fit_garch(y); record('variance','GARCH11_normal',predict_garch(garch,y,future))
    for category in METRICS:
        for name in SPECS:
            model = fit_model(name,category,x,y,feature_contract=training.feature_contract)
            values = predict(model,category,evaluation.features)
            record(category,name,values,predict(model,category,x))
            fitted[category,name] = model
            meta = {'category': category, 'model': name, 'training_observations': len(y), 'specification': SPECS[name]}
            if name == 'linear':
                scaler = model.steps[0][1]; final = model.steps[-1][1]
                meta.update(scaler_center=scaler.mean_.tolist(), scaler_scale=scaler.scale_.tolist(),
                            coefficients=np.asarray(final.coef_).tolist(), intercept=np.asarray(final.intercept_).tolist())
            metadata.append(meta)
    return {'stage':stage, 'training_end':str(training.dates[-1]), 'forecast_start':str(evaluation.dates[0]),
            'forecast_end':str(evaluation.dates[-1]), 'forecast_dates':len(future),
            'scores':comparison, 'predictions':rows, 'fits':metadata,
            'statistical_baseline_fits':{'AR1':ar_meta,'GARCH11_normal':garch_meta}}, fitted


def select(validation):
    if validation['stage'] != 'validation': raise ValueError('Selection requires validation, never test')
    chosen = {}
    for category, metric in METRICS.items():
        best = min((s for s in validation['scores'] if s['category']==category),key=lambda s:(s[metric],s['model']))
        chosen[category] = {'model':best['model'],'metric':metric,'validation_score':best[metric],
                            'selection_date':validation['forecast_end']}
    return chosen


def heldout(selection, report):
    comparisons = []; annual = []
    for category, choice in selection.items():
        baseline = {'mean':'zero_change','direction':'training_up_rate','variance':'rolling60'}[category]
        lookup = {s['model']:s for s in report['scores'] if s['category']==category}
        comparisons.append({'category':category, **choice, 'test_score':lookup[choice['model']][choice['metric']],
                            'baseline':baseline,'baseline_test_score':lookup[baseline][choice['metric']]})
    # Every candidate receives year-wise metrics; these do not select a new winner.
    groups = {}
    for r in report['predictions']:
        key = (r['category'],r['model'],r['target_date'][:4]); groups.setdefault(key,[]).append(r)
    for (category,name,year), rows in groups.items():
        annual.append({'year':year,'category':category,'model':name,'observations':len(rows),
                       **scores(category,np.array([r['actual_change_bp'] for r in rows]),np.array([r['forecast'] for r in rows]))})
    return {'selected_models':comparisons,'annual_metrics':annual,
            'interpretation':'Validation identities frozen. Year-wise and test rankings are diagnostic, not a new selection step.'}


def explain(model, training, test, names):
    """XGBoost mean forecast explanation, whether or not it beats the baseline."""
    x = test.features; y = test.changes; reference = training.features
    contribution, error = tree_shap(model,x)
    base_loss = float(np.mean((y-predict(model,'mean',x))**2))
    rng = np.random.default_rng(SEED); permutation = []
    blocks = [np.arange(i,min(i+20,len(x))) for i in range(0,len(x),20)]
    for j,name in enumerate(names):
        changes = []
        for _ in range(5):
            order = np.concatenate([blocks[k] for k in rng.permutation(len(blocks))])
            changed = x.copy(); changed[:,j] = x[order,j]
            changes.append(float(np.mean((y-predict(model,'mean',changed))**2)-base_loss))
        permutation.append({'feature':name,'mse_increase_bp2':float(np.mean(changes)),
                            'repeat_std_bp2':float(np.std(changes,ddof=1))})
    partial = []
    background = reference[np.linspace(0,len(reference)-1,min(128,len(reference)),dtype=int)]
    for j,name in enumerate(names):
        for value in np.linspace(*np.quantile(reference[:,j],[.05,.95]),15):
            changed = background.copy(); changed[:,j] = value
            partial.append({'feature':name,'feature_value':float(value),'mean_prediction_bp':float(predict(model,'mean',changed).mean())})
    return {'method':'Native exact XGBoost TreeSHAP, tree-path-dependent reference; raw mean forecast in bp',
            'shap_additivity_max_error_bp':error,'bias_bp':contribution[:,-1].tolist(),
            'shap_values_bp':contribution[:,:-1].tolist(),
            'mean_absolute_shap_bp':dict(zip(names,map(float,np.mean(np.abs(contribution[:,:-1]),axis=0)))),
            'split_gain_importance':dict(zip(names,map(float,model.feature_importances_))),
            'blocked_permutation':permutation,'partial_dependence':partial,
            'limitations':'Explanations describe a fitted model, not causal effects or proof of predictive value. Correlated features affect attribution; block permutation and marginal PDP can create unsupported feature combinations. Test explanations are diagnostic only.'}


def seed_stability(training,test):
    output = []
    for category in METRICS:
        a = fit_model('forest_d4',category,training.features,training.changes,SEED)
        b = fit_model('forest_d4',category,training.features,training.changes,SEED+1)
        pa,pb = predict(a,category,test.features),predict(b,category,test.features)
        metric = METRICS[category]
        output.append({'category':category,'model':'forest_d4','seed_a':SEED,'seed_b':SEED+1,
                       'mean_absolute_prediction_difference':float(np.mean(np.abs(pa-pb))),
                       'metric':metric,'score_a':scores(category,test.changes,pa)[metric],
                       'score_b':scores(category,test.changes,pb)[metric]})
    return output
