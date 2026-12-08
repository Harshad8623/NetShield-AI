# Methodology and limitations

The generator creates 30 sessions of 80 records with overlapping statistical distributions, a fixed seed of 42 and roughly 25% suspicious labels. Session-level shifts make records within a group related. The grouped holdout prevents rows from the same session appearing in both sets. It does not establish independence from the synthetic generator itself. We compare two fixed estimators, not tune hyperparameters on the held-out set. No real captures or independent external validation were used.

| Metric | Logistic | Forest |
|---|---:|---:|
| Accuracy | 84.06% | 84.84% |
| Precision | 76.58% | 78.07% |
| Recall | 52.80% | 55.28% |
| F1 | 62.50% | 64.73% |
| False positive rate | 5.43% | 5.22% |

640 held-out rows from eight sessions. Confusion matrices and timing are recorded in evaluation.json. A trivial majority classifier would achieve 479/640 = 74.84% accuracy on this split. Recall is weak: 76 of 161 suspicious records were missed by logistic regression. Accuracy alone would hide this. Batch inference latency excludes training, HTTP overhead and feature extraction; hardware matters. Model scores are not evidence of attack detection in production.

For future evaluation, use authorised real datasets, time- or capture-group splits, class-wise metrics, repeated splits, validation-only threshold tuning and calibration. Record dataset version, mapping, licence and uncertainty. Do not claim external validation before completing it.

Security assumptions: the application is a local research tool with no authentication. Do not expose it publicly; request size is not hardened against malicious clients. Input validation limits numeric ranges and batch length. The tool does not send or capture traffic, accept arbitrary file paths via HTTP, or load untrusted serialized models. Avoid confidential data and untrusted large CSV files. Explanation is exact for the fitted logistic model but is not causal evidence.
