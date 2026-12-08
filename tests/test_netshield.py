import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from netshield.model import FEATURES, synthetic, validate, train, explain
from netshield.api import create_app


@pytest.fixture(scope='module')
def fitted():
    return train(synthetic(), 'synthetic test')


@pytest.fixture(scope='module')
def client():
    return TestClient(create_app())


def test_determinism():
    pd.testing.assert_frame_equal(synthetic(), synthetic())


def test_validation():
    frame = synthetic(rows=2)
    frame.loc[0,'duration_s'] = np.inf
    with pytest.raises(ValueError): validate(frame)
    with pytest.raises(ValueError): validate(frame.drop(columns=['bytes']))


def test_holdout(fitted):
    _, report = fitted
    assert report['train_groups']+report['test_groups'] == 30
    assert report['train_rows']+report['test_rows'] == 2400
    for m in report['models'].values():
        assert sum(map(sum,m['confusion'])) == report['test_rows']
        assert all(0 <= m[k] <= 1 for k in ('accuracy','precision','recall','f1','false_positive_rate'))


def test_explanation(fitted):
    model,_ = fitted
    for row in explain(model,synthetic(rows=1).iloc[:5]):
        logit = row['intercept']+sum(row['log_odds_contributions'].values())
        assert row['probability'] == pytest.approx(1/(1+np.exp(-logit)))


def test_invalid_groups():
    frame=synthetic(groups=3)
    with pytest.raises(ValueError): train(frame,'fixture')


def test_dashboard_and_report(client):
    assert client.get('/').status_code == 200
    assert 'synthetic' in client.get('/api/evaluation').json()['source']


def test_predict(client):
    row=synthetic(rows=1)[FEATURES].iloc[0].to_dict()
    response=client.post('/api/predict',json={'flows':[row]})
    assert response.status_code == 200
    assert len(response.json()['predictions']) == 1
    row['syn_fraction']=2
    assert client.post('/api/predict',json={'flows':[row]}).status_code == 422


def test_batch_limits(client):
    assert client.post('/api/predict',json={'flows':[]}).status_code == 422
    row=synthetic(rows=1)[FEATURES].iloc[0].to_dict()
    assert client.post('/api/predict',json={'flows':[row]*101}).status_code == 422
