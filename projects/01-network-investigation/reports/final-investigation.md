# When network evidence changes the story

**P01 | Technical release v1 | 15 December 2026 | AI-assisted, controlled offline research**

## Executive summary
This project evaluates how incomplete DNS observations distort analysis. In a deterministic study with equal 75% underlying response rates across three traffic cohorts, a 96-byte capture limit caused complete-record analysis to report 75%, 0% and undefined. The aggregate observed ratio was 37.5% (30/80), compared with fixture truth of 75% (90/120). The difference is 37.5 percentage points. A question-aware interpretation recovered the missing TXT pairs without asserting answer validity. This is a measured illustration of documented capture and protocol limitations, not a newly discovered vulnerability.

## Methodology
Use offline raw IPv4/UDP DNS fixtures, no packet transmission. Generate six PCAP cases and verify digests. Independently decode DNS using dnspython via a separate Python reader. Compare header, question-aware and complete-record evidence tiers. Test mixed UDP, duplicate records, ID reuse, mismatched questions, retries, late and early responses, and DNS TC distinct from capture truncation. Model coverage using known pairs across 120 synthetic transactions, two response conditions, eight capture limits, and three policies (144 comparison rows). Cross-check every row with a fixed-length arithmetic oracle. See design.md and the four ADRs for decisions.

## Findings
| ID | Result | Interpretation |
| --- | --- | --- |
| F1 | Four missing reply records reduce observed pairs from 20 to 16 | Missing observation does not establish missing transmission |
| F2 | 60-byte limit: 20 question-aware pairs vs 0 complete-record pairs | Partial evidence can support correlation, not full answer validity |
| F3 | Wrong question: 1 header pair vs 0 question-aware pairs | Header-only matching can associate the wrong message |
| F4 | 96-byte limit: 37.5% observed vs 75% fixture response rate | Unequal message visibility biases the sample and ratio |
| F5 | With all replies present, same limit yields 100%, 0%, undefined by cohort | Bias persists even with identical underlying service behaviour |

At 96 bytes, complete-record analysis includes 40 short A queries with 30 pairs, 40 short TXT queries with zero pairs and 40 long A queries with no usable question denominator. This produces the apparent 30/80 ratio. Question-aware matching in the coverage model recovers 30 short TXT pairs. Header coverage in the model benefits from pre-known pairing; it is not an operational correlation benchmark.

## Recommendation
Report per-cohort visibility, provisional matches, complete-decode evidence, unknowns and ambiguity separately. Never turn no denominator into zero. Corroborate suspected service failure using authorised resolver/client telemetry. Full message decoding does not prove application receipt or semantic answer correctness.

## Validation and review
Exact source blobs were matched against the local execution copy. All three programs were rerun: 6 pilot scenarios, 3 malformed capture rejections, 14 expanded scenarios, 5 additional assertions, 6 SHA-256 digests and 144 coverage rows verified. Reproduced JSON matches stored evidence after canonicalisation. The arithmetic oracle rejects duplicate rows, missing rows, wrong counts and wrong rates in four deliberately corrupted copies. No Wireshark/TShark or independent human review has occurred. Review is AI-assisted, using a separate decoder and mathematical check.

## Limitations and attribution
Synthetic fixed raw IPv4/UDP header assumptions, one question, no general-purpose packet parser or production accuracy estimate. Timing window and message sizes are fixture-specific. Coverage comparisons are not independent incidents and use known pairs. No IPv6/TCP/encrypted DNS or arbitrary workload validation. No exhaustive novelty review. AI led the technical implementation and validation; Maaz's own reproduction, comprehension and contributions remain to be established separately before claiming personal CV achievements. The owner approved technical delivery; public visibility and candidate readiness are separate decisions.
