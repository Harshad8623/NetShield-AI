"""Local-only API for an offline, synthetic demonstration model."""
from pathlib import Path
from typing import Annotated
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field, ConfigDict
from netshield.model import train, synthetic, explain


class Flow(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    duration_s: float = Field(ge=.000001,le=86400)
    packets: int = Field(ge=1,le=10_000_000)
    bytes: float = Field(ge=0,le=1e12)
    syn_fraction: float = Field(ge=0,le=1)
    reset_fraction: float = Field(ge=0,le=1)


class Batch(BaseModel):
    flows: Annotated[list[Flow], Field(min_length=1,max_length=100)]


def create_app():
    estimator, report = train(synthetic(), 'synthetic demo (not real traffic)')
    app = FastAPI(title='NetShield AI',version='0.1.0')

    @app.get('/', response_class=HTMLResponse)
    def dashboard():
        return HTMLResponse(Path(__file__).with_name('dashboard.html').read_text(),headers={'Content-Security-Policy':"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'",'Cache-Control':'no-store'})

    @app.get('/api/evaluation')
    def evaluation():
        return report

    @app.post('/api/predict')
    def predict(batch: Batch):
        frame = pd.DataFrame([flow.model_dump() for flow in batch.flows])
        return {'source':report['source'],'model':'logistic','predictions':explain(estimator,frame)}

    return app
