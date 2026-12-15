# ADR-0002: Separate correlation confidence from service success
Status: implemented; owner review pending.
Context: complete-record filtering discards partial evidence; header-only correlation can match the wrong question.
Alternatives: full-only, header-only, layered confidence.
Decision: header provisional; question-aware uses addresses, ports, ID, name, type and class; complete decode is a higher evidence tier. Repeated keys ambiguous; fixture-only 2 ms window. Inspired by RFC 5452 section 9.1, not resolver compliance.
Consequences: abstains on some legitimate retries; no authentication or service success inference. Validate using mismatch, reused ID, retry and timing cases.
