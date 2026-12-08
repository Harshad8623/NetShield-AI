# Proof-of-concept video guide

Record your own 4–5 minute demonstration after running the project.

1. Explain the offline detection problem and disclose the synthetic source.
2. Run the CLI, show the group split and compare both models. Explain why recall and false positives matter.
3. Start the dashboard and classify a simulated flow. Explain positive and negative log-odds contributions, then show invalid input rejection in the API docs.
4. Run the tests and discuss the missed suspicious records. Explain how you would validate against an authorised external dataset.
5. Describe your personal contributions honestly. Do not present the scores as real traffic accuracy or claim a video exists until recorded.

Interview questions: Why split by session? Why fit scaling only on training data? What is the difference between precision and recall? What is a false positive? Why use logistic regression for explanation? What does a positive log-odds contribution mean? Why might the model fail on real traffic?
