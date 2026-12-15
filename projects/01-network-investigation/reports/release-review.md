# Final technical review — 2026-12-15

Release scope is AI-assisted, bounded offline research directed by Maaz Shaikh.

## Reproduction evidence
Exact source blob IDs matched local copies: experiment.cjs 3948a753024b7cd9f5b1da5fa037f09b1866cdf0; validate.py 7835bcb3e31e0e5e52ade17f6228de34a5892ba5; coverage_bias.py 6e3cbb16a0e3e7407b08cbb7a6896d52d2173f66. Reran Node v22.16.0, Python 3.13.5, dnspython 2.8.0. Repeat outputs identical to earlier local output. Parsed remote evidence canonical fingerprints matched local (validation 1bd4e397, coverage a80f7ac3; FNV-1a 32-bit comparison, not cryptographic integrity). Six capture SHA-256 hashes verified. Added a reproducible arithmetic oracle; it checks all 144 unique rows and rejects four deliberately corrupted copies (wrong count, missing row, duplicate row, wrong rate). Oracle local Git blob: 4baaac771fd4a489066149ab03bce9c0f80ec771.

## Review dispositions
High: unsupported novelty — corrected: documented mechanisms, original bounded quantification only.
High: confusion of response ratio and application success — corrected evidence terminology.
High: biased denominator — per-cohort coverage and undefined categories preserved.
Medium: known-pair coverage model — explicitly distinguished from correlation validation.
Medium: prior arithmetic cross-check lacked a standalone reproducible script — added review_oracle.py.
Medium: independent human and Wireshark reviews unavailable — disclosed; separate parser and arithmetic cross-check support scoped technical release, not human endorsement.
Medium: attribution — AI-assisted methods and execution provenance documented; a technical concepts guide supports reproducibility.
No unresolved material numerical discrepancy found in this rerun. The review is limited to the technical evidence and does not constitute independent human validation.

## Boundaries
Technical release v1 has been merged into main. No production security assurance, new vulnerability or independent human validation claimed.
