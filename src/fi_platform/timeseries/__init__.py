"""M6 statistical and time-series research with chronological evaluation."""
from .data import ForecastData,make_features,split_masks,rolling_std
from .diagnostics import descriptive,stationarity,dependence,hac_mean_test
from .regression import fit_regression
from .models import fit_arima,predict_arima,fit_garch,predict_garch,garch_recursion,variance_baseline
from .evaluation import mean_scores,classification_scores,variance_scores
from .study import select_validation

__all__=['ForecastData','make_features','split_masks','rolling_std','descriptive','stationarity','dependence',
    'hac_mean_test','fit_regression','fit_arima','predict_arima','fit_garch','predict_garch','garch_recursion',
    'variance_baseline','mean_scores','classification_scores','variance_scores','select_validation']
