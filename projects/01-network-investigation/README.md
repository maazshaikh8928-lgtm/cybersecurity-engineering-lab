# P01 — When capture evidence is incomplete

**Question:** Can a DNS investigation distinguish missing evidence from a missing response?

## Design

A deterministic synthetic fixture contains 20 successful IPv4/UDP DNS exchanges, with unique client ports and transaction IDs. All packets are constructed offline using documentation IP ranges and the reserved example domain. The fixture is not captured from a real network. Create classic PCAP (little-endian, microsecond timestamps, raw IPv4 link type 101) and compare six observation conditions.

Two analysis policies are compared: (1) require complete packet records before matching DNS headers; (2) allow a complete DNS header even when the rest of the packet is truncated. Neither validates DNS answer content. Matching is by client/server IPs and ports and DNS ID, not merely ID. Exact record duplicates are identified using timestamps, lengths and captured bytes. This is not a general-purpose DNS parser or detector.

## Reproduce

Requires Node.js (no packages, network or elevated permissions). From this directory run:

    node experiment.cjs generated

The command produces six PCAPs, results.json and SHA-256 hashes. Open each capture in Wireshark or use TShark locally; record its version, frame counts and DNS interpretation. Compare with [pilot results](evidence/pilot-results.json).

Useful Wireshark fields: frame.len, frame.cap_len, dns.id, dns.flags.response. Use frame.cap_len < frame.len to inspect capture truncation (not the DNS protocol TC bit). The independent dissection has not yet been performed.

## Pilot outcome

The underlying fixture has 20 responses in every case. Removing four response records leaves four observed queries unmatched. At a 60-byte snapshot length, all 20 response records are truncated; header pairing still finds 20 exchanges while the complete-record policy finds none. This does not prove that the DNS answer was valid or received by the application. At 30 bytes, no complete DNS headers are available, so classify the evidence as insufficient, not as zero failures.

See [test plan](test-plan.md), [sources](sources.md) and [limitations](reports/pilot-report.md). No production claims.
