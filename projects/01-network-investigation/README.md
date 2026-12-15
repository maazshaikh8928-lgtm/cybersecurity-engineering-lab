# P01 — When network evidence changes the story

**Technical release v1:** completed controlled offline experiments; candidate reproduction and external review remain open.

Read the [technical report](reports/final-investigation.md), [release review](reports/release-review.md), [learning and interview guide](reports/maaz-learning-guide.md), [design](design.md), [ADRs](adrs/) and [evidence](evidence/). Editable [architecture diagram](diagrams/evidence-flow.drawio).

## Reproduce
Use Node.js and Python with the pinned dependency:
```sh
python -m venv .venv
# Activate the environment for your operating system.
python -m pip install -r requirements.txt
node experiment.cjs generated
python validate.py generated
python coverage_bias.py > generated/coverage-results.json
python review_oracle.py generated/coverage-results.json
```
Compare the parsed evidence and capture hashes. No experiment network I/O; dependency installation may use a package index. No real-world vulnerability, operational accuracy or candidate proficiency claim.
