# ADR-0001: Deterministic offline fixtures
Status: implemented in release v1.
Context: known ground truth, zero-cost safe reproduction. Alternatives: live captures, public datasets, synthetic files.
Decision: synthetic raw IPv4 UDP DNS PCAP, documented IP ranges, no transmission.
Tradeoff: privacy and causality versus external validity. Validate with controlled cases and hashes.
