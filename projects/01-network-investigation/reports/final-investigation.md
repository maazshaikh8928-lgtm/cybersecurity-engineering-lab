# When network evidence changes the story
2026-12-15 | Private controlled training research | Technical report candidate

## Executive summary
Two failure mechanisms in DNS investigation: truncated evidence can hide a reply; incomplete correlation keys can associate a reply with the wrong question. A separate experiment shows selection bias: equal underlying response rates can yield unequal measured rates or missing cohorts. These are original controlled experiments illustrating known protocol/capture principles, not a claim of a new vulnerability, product defect or first discovery.

## Findings and evidence
F1: 20 successful fixture exchanges; four omitted response records produce 16 matches and four query-only. Missing observation is not proof of absent transmission.
F2: at 60-byte capture, question-aware pairs 20/20; complete-record pairs 0/20. At 30 bytes all 40 records unclassified.
F3: mismatched question gives one header match and zero question matches. Reused key across two distinct questions: header ambiguous, question policy pairs two. Repeated same question ambiguous; conservative fixture time window excludes late and pre-query response. Protocol TC and capture truncation measured separately.
F4 (coverage bias): 120 synthetic query/response fixtures, 3 cohorts of 40, two reply conditions (all present or 10 absent per cohort), 8 capture limits, 3 evidence policies = 144 result rows, not 144 independent incidents. At 96 bytes with 30 true replies per cohort, complete-decode rates are 75% short A, 0% short TXT (30 false unmatched), undefined long A (40 unknown queries). Question-aware restores 30/40 TXT matches without asserting answer validity; long A remains unknown. Aggregate complete-decode ratio 30/80 = 37.5% versus true 90/120 = 75%; denominator changed. At full capture all cohorts recover 75%. Header-only returns 90 matches here because ground truth pairs are already known in this coverage model; the separate correlation test shows why that cannot justify header-only operational matching.
F5: with all replies present, same 96-byte limit yields 100%, 0%, undefined; 40 false unmatched TXT replies. This rules out unequal true service behaviour as the cause in the fixture.

## Recommendation
Report observed-pair coverage by cohort, unknown and provisional evidence separately; never turn an absent denominator into zero. Check capture metadata, timestamp quality and DNS question identity; corroborate using authorised resolver/client logs or alternate observation. Distinguish full decode from semantic answer validity or application receipt.

## Validation and limitations
Node pilot 6/6 and 3 malformed cases rejected. Python validator 14/14 and 5 extra assertions, plus capture hashes. Coverage sweep 144 rows, focal assertions and byte-length oracle passed. Synthetic IPv4/UDP fixed overhead, one question; no real-network benchmark, IPv6, TCP, encrypted DNS, fragmentation, arbitrary traffic or answer semantics. Coverage sweep uses known pairs, not operational correlation. Packet sizes are fixture-specific. No Wireshark/TShark or human review performed. Scope and results do not imply previously unknown behaviour. Candidate reproduction/understanding and release approval remain open.
