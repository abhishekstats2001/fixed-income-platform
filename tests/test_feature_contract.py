from types import SimpleNamespace
from datetime import date, timedelta
import numpy as np
import pytest
from fi_platform.timeseries.data import canonical_features, make_features
from fi_platform.ml.models import fit_model, predict
from fi_platform.validation.reference import feature_reference, tree_predict
from fi_platform.validation.reference import xgboost_predict


def test_equivalent_arithmetic_and_persisted_tree_contract():
    rng=np.random.default_rng(34)
    levels=.035+np.cumsum(rng.normal(0,.0003,(420,2)),axis=0)
    panel=SimpleNamespace(keys=(2.,10.),levels=levels,dates=tuple(date(2020,1,1)+timedelta(days=i) for i in range(420)))
    data=make_features(panel,panel.dates[21],panel.dates[-1],'bp-8dp-v2')
    rebuilt,_=feature_reference(panel,data.source_indices,'bp-8dp-v2')
    np.testing.assert_array_equal(data.features,rebuilt)
    model=fit_model('lightgbm_l7','mean',data.features[:300],data.changes[:300],feature_contract=data.feature_contract)
    p=predict(model,'mean',data.features[300:])
    for delta in [-1e-12,1e-12]:
        np.testing.assert_array_equal(p,predict(model,'mean',rebuilt[300:]+delta))
    dump=model.booster_.dump_model();dump['fi_feature_contract']=data.feature_contract
    np.testing.assert_allclose(p,tree_predict(dump,rebuilt[300:]),atol=1e-12)
    assert data.subset(np.arange(len(data.dates))<100).feature_contract=='bp-8dp-v2'


def test_precision_does_not_erase_material_change_or_rewrite_legacy():
    x=np.array([[1.23456789000002,350.00000000000006]])
    np.testing.assert_array_equal(canonical_features(x,'raw-v1'),x)
    assert not np.array_equal(canonical_features(x),canonical_features(x+1e-4))
    with pytest.raises(ValueError):canonical_features(x,'unknown')
    with pytest.raises(ValueError):canonical_features([[np.nan]])


def test_selected_xgboost_has_separate_export_reference():
    import json
    rng=np.random.default_rng(71);x=rng.normal(size=(400,6));y=x[:,0]*2+rng.normal(size=400)
    model=fit_model('xgboost_d3','mean',x[:300],y[:300],feature_contract='bp-8dp-v2')
    dump=json.loads(model.get_booster().save_raw(raw_format='json'));dump['fi_feature_contract']='bp-8dp-v2'
    np.testing.assert_allclose(xgboost_predict(dump,x[300:]),predict(model,'mean',x[300:]),atol=1e-6)
    dump['learner']['objective']['name']='binary:logistic'
    with pytest.raises(ValueError):xgboost_predict(dump,x[300:])
