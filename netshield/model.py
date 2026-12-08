"""Train and evaluate classifiers on numeric, labelled flow records."""
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score, accuracy_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ['duration_s', 'packets', 'bytes', 'syn_fraction', 'reset_fraction']
BOUNDS = [(0.000001, 86400), (1, 1e7), (0, 1e12), (0, 1), (0, 1)]


def synthetic(seed=42, groups=30, rows=80):
    """Overlapping simulated patterns, not captured traffic or real attacks."""
    rng = np.random.default_rng(seed)
    output = []
    for group in range(groups):
        shift = rng.normal(0, .35)
        for _ in range(rows):
            label = int(rng.random() < .25)
            duration = np.exp(rng.normal(1.4 - .6*label + shift, .9))
            packets = max(1, int(np.exp(rng.normal(3 + .45*label + shift, .8))))
            size = packets * int(rng.uniform(40, 1000))
            syn = rng.beta(1.5 + label*2, 5)
            reset = rng.beta(1 + label, 12)
            output.append([duration, packets, size, syn, reset, label, f'session-{group}'])
    return pd.DataFrame(output, columns=FEATURES+['label','group'])


def validate(frame):
    if not set(FEATURES).issubset(frame.columns):
        raise ValueError('Missing flow features')
    x = frame[FEATURES].apply(pd.to_numeric, errors='raise')
    if not np.isfinite(x.to_numpy()).all():
        raise ValueError('Features must be finite')
    for key, (lo, hi) in zip(FEATURES, BOUNDS):
        if not x[key].between(lo, hi).all():
            raise ValueError(f'{key} outside accepted range')
    return x


def train(frame, source, seed=42):
    x = validate(frame)
    if not {'label','group'}.issubset(frame.columns):
        raise ValueError('CSV requires label and group columns')
    y = pd.to_numeric(frame['label'], errors='raise')
    groups = frame['group']
    if set(y) != {0,1} or groups.isna().any() or groups.nunique() < 4:
        raise ValueError('Need both binary labels and at least four non-null session groups')
    a, b = next(GroupShuffleSplit(n_splits=1, test_size=.25, random_state=seed).split(x,y,groups))
    if y.iloc[a].nunique() != 2 or y.iloc[b].nunique() != 2:
        raise ValueError('Both splits must contain both labels; supply more representative groups')
    models = {'logistic':make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, random_state=seed)),
              'forest':RandomForestClassifier(n_estimators=80, max_depth=8, random_state=seed, n_jobs=1)}
    report = {'source':source,'seed':seed,'train_rows':len(a),'test_rows':len(b),'train_groups':int(groups.iloc[a].nunique()),'test_groups':int(groups.iloc[b].nunique()),'models':{}}
    for name, estimator in models.items():
        estimator.fit(x.iloc[a], y.iloc[a])
        start = time.perf_counter()
        pred = estimator.predict(x.iloc[b])
        elapsed = time.perf_counter()-start
        tn, fp, fn, tp = confusion_matrix(y.iloc[b],pred,labels=[0,1]).ravel()
        report['models'][name] = {'accuracy':float(accuracy_score(y.iloc[b],pred)), 'precision':float(precision_score(y.iloc[b],pred,zero_division=0)), 'recall':float(recall_score(y.iloc[b],pred,zero_division=0)), 'f1':float(f1_score(y.iloc[b],pred,zero_division=0)), 'false_positive_rate':float(fp/(fp+tn)), 'confusion':[[int(tn),int(fp)],[int(fn),int(tp)]], 'batch_ms_per_row':elapsed*1000/len(b)}
    return models['logistic'], report


def explain(estimator, frame):
    x = validate(frame)
    scaler, classifier = estimator.steps[0][1], estimator.steps[1][1]
    contributions = scaler.transform(x)*classifier.coef_[0]
    probabilities = estimator.predict_proba(x)[:,1]
    return [{'probability':float(p),'label':int(p>=.5),'intercept':float(classifier.intercept_[0]),'log_odds_contributions':dict(zip(FEATURES,map(float,c)))} for p,c in zip(probabilities,contributions)]
