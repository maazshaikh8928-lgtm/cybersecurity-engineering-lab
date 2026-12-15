# Execution record — 2026-12-15

Assistant Linux container, not Maaz's device. Node v22.16.0, Python 3.13.5, dnspython 2.8.0 already installed. No network I/O or paid resources.

- Retrieved experiment.cjs (Git blob 3948a753024b7cd9f5b1da5fa037f09b1866cdf0); ran node experiment.cjs generated. 6 scenario assertions, 3 malformed inputs rejected.
- Ran python validate.py generated; 14 scenarios and 5 additional assertions passed, six SHA-256 capture digests verified.
- Ran python coverage_bias.py; 144 result rows produced, all invariants and five focal assertions passed. Separate byte-length oracle agreed on visible queries, observed pairs and false unmatched for every row.
- Evidence JSON transcribed from actual structured outputs. JSON formatting may differ; compare parsed values. No claim of independent human review or Wireshark execution.
- Validated local source Git blobs: validate.py 7835bcb3e31e0e5e52ade17f6228de34a5892ba5; coverage_bias.py 6e3cbb16a0e3e7407b08cbb7a6896d52d2173f66.
