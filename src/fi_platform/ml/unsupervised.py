"""Train-fitted risk factors, statistical states and explicitly labelled probes."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.metrics import adjusted_rand_score, silhouette_score
from .models import SEED, binary_scores


def finite_matrix(x):
    x = np.asarray(x, dtype=float)
    if x.ndim != 2 or len(x) < 2 or not np.isfinite(x).all(): raise ValueError('Finite matrix required')
    return x


def risk_factors(train, test):
    train, test = finite_matrix(train), finite_matrix(test)
    pca = PCA(n_components=3, svd_solver='full').fit(train)
    # Resolve arbitrary sign for reproducible presentation only.
    for row in pca.components_:
        if row[np.argmax(np.abs(row))] < 0: row *= -1
    transformed = pca.transform(test); reconstructed = pca.inverse_transform(transformed)
    covariance = np.cov(train, rowvar=False, ddof=1)
    eigenvalues = np.linalg.eigvalsh(covariance)[::-1]
    return {'training_center_bp': pca.mean_.tolist(), 'loadings': pca.components_.tolist(),
            'explained_variance_ratio': pca.explained_variance_ratio_.tolist(),
            'eigenvalues_bp2': pca.explained_variance_.tolist(),
            'eigenvalue_reference_max_error': float(np.max(np.abs(eigenvalues[:3]-pca.explained_variance_))),
            'orthogonality_error': float(np.max(np.abs(pca.components_@pca.components_.T-np.eye(3)))),
            'test_reconstruction_rmse_bp': float(np.sqrt(np.mean((test-reconstructed)**2))),
            'test_scores_bp': transformed.tolist(),
            'interpretation': 'Unscaled ten-tenor changes in bp; empirical covariance factors, not causal economic factors.'}


def states(train, refit, test):
    # Features already available at each forecast origin: level, slope, past vol.
    train, refit, test = [finite_matrix(x)[:, [3, 4, 5]] for x in (train, refit, test)]
    scale = StandardScaler().fit(refit); z = scale.transform(refit)
    model = KMeans(n_clusters=3, n_init=20, random_state=SEED).fit(z)
    centers = scale.inverse_transform(model.cluster_centers_)
    order = np.argsort(centers[:, 0]); mapping = np.argsort(order)
    labels = mapping[model.predict(scale.transform(test))]
    alt = KMeans(n_clusters=3, n_init=20, random_state=SEED+1).fit(z)
    old_scale = StandardScaler().fit(train)
    old = KMeans(n_clusters=3, n_init=20, random_state=SEED).fit(old_scale.transform(train))
    transitions = np.zeros((3, 3), dtype=int)
    for a, b in zip(labels[:-1], labels[1:]): transitions[a, b] += 1
    return {'names': ['lower-yield state', 'middle-yield state', 'higher-yield state'],
            'feature_names': ['level_10y_bp', 'slope_10y_2y_bp', 'past_20_std_bp'],
            'centers': centers[order].tolist(), 'scaler_center': scale.mean_.tolist(),
            'scaler_scale': scale.scale_.tolist(), 'test_labels': labels.tolist(),
            'test_counts': np.bincount(labels, minlength=3).tolist(), 'transition_counts': transitions.tolist(),
            'training_silhouette': float(silhouette_score(z, model.labels_, sample_size=min(1000,len(z)), random_state=SEED)),
            'seed_stability_adjusted_rand': float(adjusted_rand_score(model.labels_, alt.labels_)),
            'refit_stability_adjusted_rand': float(adjusted_rand_score(old.labels_, model.predict(scale.transform(train)))),
            'interpretation': 'Unsupervised statistical grouping available at forecast origin, not recession labels or a supervised regime forecast.'}


def injected_copy(x, kind, magnitude):
    x = finite_matrix(x).copy()
    if x.shape[1] != 10 or not np.isfinite(magnitude) or magnitude <= 0: raise ValueError('Ten tenors and positive bp magnitude required')
    sign = np.where(np.arange(len(x)) % 2, -1, 1)
    if kind == 'single_tenor': x[np.arange(len(x)), np.arange(len(x)) % 10] += sign*magnitude
    elif kind == 'parallel': x += sign[:, None]*magnitude
    elif kind == 'twist': x += sign[:, None]*np.linspace(-magnitude, magnitude, 10)
    else: raise ValueError('Unknown injection')
    return x


def anomaly_study(train, validation, test):
    train, validation, test = map(finite_matrix, (train, validation, test))
    scale = StandardScaler().fit(train)
    if np.any(scale.var_ <= 0): raise ValueError('Constant anomaly feature')
    model = IsolationForest(n_estimators=200, max_samples=min(256,len(train)), random_state=SEED, n_jobs=1).fit(scale.transform(train))
    alternative = IsolationForest(n_estimators=200, max_samples=min(256,len(train)), random_state=SEED+1, n_jobs=1).fit(scale.transform(train))
    scoring = {'max_abs_z': lambda x: np.max(np.abs(scale.transform(x)), axis=1),
               'isolation_forest': lambda x: -model.score_samples(scale.transform(x))}
    thresholds = {name: float(np.quantile(fn(validation), .99, method='higher')) for name, fn in scoring.items()}
    real = {}; synthetic = []; predictions = {}
    for name, fn in scoring.items():
        value = fn(test); flags = value > thresholds[name]; predictions[name] = flags
        real[name] = {'scores': value.tolist(), 'alerts': flags.tolist(), 'threshold': thresholds[name],
                      'validation_alert_rate': float(np.mean(fn(validation) > thresholds[name])),
                      'test_alert_rate': float(flags.mean())}
        for kind in ('single_tenor', 'parallel', 'twist'):
            for magnitude in (25., 50., 100.):
                injected = fn(injected_copy(test, kind, magnitude)) > thresholds[name]
                truth = np.r_[np.zeros(len(test), dtype=int), np.ones(len(test), dtype=int)]
                flags_both = np.r_[flags, injected].astype(int)
                synthetic.append({'model': name, 'injection': kind, 'magnitude_bp': magnitude,
                                  'controls': len(test), 'injected': len(test), **binary_scores(truth, flags_both)})
    alt_threshold = float(np.quantile(-alternative.score_samples(scale.transform(validation)), .99, method='higher'))
    alt_flags = -alternative.score_samples(scale.transform(test)) > alt_threshold
    first = predictions['isolation_forest']; union = np.sum(first | alt_flags)
    return {'fit_scope': 'train only; 99th-percentile thresholds calibrated on validation only, strict >',
            'scaler_center': scale.mean_.tolist(), 'scaler_scale': scale.scale_.tolist(),
            'real_unlabelled': real, 'synthetic_benchmarks': synthetic,
            'seed_flag_agreement': float(np.mean(first == alt_flags)),
            'seed_alert_jaccard': float(np.sum(first & alt_flags)/union) if union else None,
            'limitations': 'No real anomaly ground truth. Precision/recall/FPR/FNR apply only to paired unmodified controls and injected copies at 50% synthetic prevalence. Genuine market moves may trigger controls; these are not established real false positives. Large innovations are not necessarily data errors.'}
