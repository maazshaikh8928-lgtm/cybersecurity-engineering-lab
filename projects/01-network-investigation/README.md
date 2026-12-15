# P01 — When network evidence changes the story

Read [design](design.md), [technical report](reports/final-investigation.md), [critical review](reports/technical-review.md), [ADRs](adrs/) and [evidence](evidence/).

Reproduce from this directory with Node and Python, using a virtual environment and the pinned dependency:
```sh
node experiment.cjs generated
python -m pip install -r requirements.txt
python validate.py generated
python coverage_bias.py
```
The experiments perform no network activity; dependency installation may need access to a package index or an offline wheel. Generated captures are ignored, reproducible from source. Compare parsed evidence values and SHA-256 hashes.

Status: bounded technical experiments executed; candidate/human review and release gates pending. Wireshark not executed. No claim of novel vulnerability or commercial experience.
