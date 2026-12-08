# NetShield AI

An offline network-flow classification lab comparing logistic regression and a random forest. It uses simulated labelled flow records by default, not captured network traffic. It is a learning prototype, not a production IDS or a tool for scanning networks.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m netshield.cli
uvicorn netshield.api:create_app --factory --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the dashboard; API documentation is at /docs. Use localhost only. The API trains the demonstration model at startup and does not accept model files or capture packets.

## Design

```mermaid
flowchart LR
    A[Simulated or authorised CSV records] --> B[Validate numeric features]
    B --> C[Split by session group]
    C --> D[Logistic regression]
    C --> E[Random forest]
    D --> F[Held-out evaluation]
    E --> F
    D --> G[Local prediction and log-odds explanation]
```

The CLI accepts an optional labelled CSV for offline evaluation. The API always uses synthetic data. The training scaler is fitted only on the training split. The logistic model is used for serving because its contributions can be explained exactly, not because it is the highest-scoring model.

## Use a different dataset

Use only public or authorised records. Prepare columns `duration_s`, `packets`, `bytes`, `syn_fraction`, `reset_fraction`, `label`, `group`. Duration is in seconds; fractions are in [0,1]; labels are 0 (normal) and 1 (suspicious); group identifies an independent session or capture. Use semantically correct conversions rather than renaming unrelated features. Both splits must contain both labels. Do not include IP addresses or other personal identifiers.

```bash
python -m netshield.cli --csv my_authorised_flows.csv --output report.json
```

This is a fixed schema, not an automatic CICIDS/UNSW dataset importer. External CSV provenance is not verified by the program.

## API

`GET /api/evaluation` returns metrics. `POST /api/predict` accepts an object with a `flows` array (1–100 records). Example:

```json
{"flows":[{"duration_s":3,"packets":40,"bytes":12000,"syn_fraction":0.4,"reset_fraction":0.1}]}
```

A prediction includes a model probability, binary label, intercept and per-feature contributions to log odds. The contributions sum with the intercept to the model logit. The probability is not a calibrated real-world threat probability.

## Results and limitations

See [evaluation.json](docs/evaluation.json) for the actual development run and [methodology](docs/methodology.md) for interpretation and caveats. [Demo guide](docs/demo.md) explains how to record your own proof of concept. Eight local automated tests passed. Docker and interactive browser rendering have not been independently verified.

This starter was developed with AI coding assistance. Review it, reproduce the results, make your own improvements, and accurately describe your contribution when presenting it.
