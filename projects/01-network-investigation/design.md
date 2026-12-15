# P01 design and acceptance criteria

Business problem: analysts may misread incomplete evidence as a network outage or report biased service-health metrics. Goal: quantify these effects and propose defensible interpretation.

R1 Offline deterministic known-truth fixtures; no network I/O.
R2 Six initial conditions and malformed inputs.
R3 Independent DNS decoding and capture digest verification.
R4 Additional cases for question identity, retries, timing, mixed UDP and TC.
R5 Controlled cohort study with equal true response rates, varying capture coverage and two ground-truth conditions.
R6 Report per-cohort coverage, provisional matches, question-aware matches and full-decode matches; distinguish unknown from failure.
R7 Reproducible commands, raw evidence, ADRs, critical review, limitations.
R8 Document reproducibility, execution provenance, technical limitations and release approval.

Flow: synthetic fixture generator -> classic PCAP + digests -> separate Python reader/dnspython -> conservative correlation -> assertions and evidence. Separate coverage study builds DNS message bytes and models fixed 28-byte IPv4/UDP overhead, not a live PCAP or production detector. See ADRs.
