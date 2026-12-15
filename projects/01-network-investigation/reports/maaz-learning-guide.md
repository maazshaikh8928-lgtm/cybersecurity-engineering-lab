# P01 — Learning and interview guide for Maaz

## 1. What problem did the laboratory investigate?
A network security analyst does not observe the entire real network. They observe evidence collected by a tool. If the evidence is incomplete, a perfectly healthy network can look faulty. The project investigates when that happens and how to avoid unsupported conclusions. It is an AI-assisted offline research exercise, not an assessment of Zoffec or a production customer.

## 2. Concepts to understand first
- DNS translates names into information such as an IPv4 address (A record) or text (TXT record).
- A packet carries network headers and message bytes. UDP provides datagrams without a guarantee of delivery. DNS transaction identifiers help associate requests and replies.
- PCAP stores captured records, timestamps, captured lengths and original lengths. SnapLen limits bytes retained per record. This differs from DNS's TC (truncated message) flag.
- A missing capture record is not proof the packet never existed. A matched DNS question is not proof the answer was correct or that the application received it.
- A denominator is the number of observations included in a ratio. If no questions are usable, the ratio is undefined, not zero.

## 3. Design and architecture
Read design.md and ADRs 0001–0004. We use synthetic known-truth fixtures because they let us establish what really happened without inspecting a real network. The Node experiment writes classic PCAP files and their SHA-256 hashes. A separately implemented Python reader uses dnspython to parse DNS messages; it compares header, question and full-record evidence. A second Python experiment varies capture limits and DNS message lengths using known request/reply pairs. A separate arithmetic oracle checks all coverage rows. This last study is a coverage model, not a general packet correlation benchmark.

## 4. First experiment: missing or damaged observations
Twenty synthetic exchanges all contain replies. The baseline has 40 records and 20 pairs. Omit four reply records: only 16 pairs are observable. Duplicate four reply records: 44 records, but only 20 pairs. Restrict capture to 60 bytes: headers and questions allow 20 pairs, whereas a full-record policy counts zero because every reply is cut short. At 30 bytes, all 40 records lack usable DNS headers. Reverse record order: 39 adjacent timestamp reversals; the set-based counts remain unchanged. Malformed files are rejected rather than silently processed.

## 5. Second experiment: wrong associations
A DNS ID alone is insufficient. Different questions can reuse an ID, and a reply may have a different question from the request. The expanded validator incorporates the network endpoints and question name, type and class. In one fixture, header-only matching counts a wrong-question reply as a pair; question-aware matching correctly counts none. When two questions share a key, the header approach marks them ambiguous; including question identity produces two pairs. A repeated same question remains ambiguous. A 2 ms matching window was selected for this artificial fixture, not as a real DNS recommendation. RFC 5452 section 9.1 motivates question identity, but the laboratory is not a resolver compliance implementation.

## 6. Main finding: measurement bias
Three groups each contain 40 requests: short A questions, short TXT questions, and long A questions. Each has exactly 30 replies (75%). The complete synthetic raw IPv4/UDP query/reply sizes are 59/75, 59/172 and 114/130 bytes respectively. At a 96-byte limit, short A questions and replies fit. Short TXT questions fit but replies do not fit in full. Long A questions themselves do not fit sufficiently for question-aware interpretation. The complete-record method therefore observes 30/40 (75%), 0/40 (0%), and 0 usable questions (undefined). Combined visible denominator: 80; observed pairs: 30; apparent rate 37.5%. Ground-truth denominator: 120; actual fixture replies: 90; rate 75%. Difference: 37.5 percentage points, not a universal 50% error. Question-aware analysis restores 30 TXT pairs but does not restore long-question coverage or establish valid answers. With 100% underlying replies, the same capture limit still yields 100%, 0%, and undefined. The differences arise from capture coverage, not unequal underlying service behaviour.

The sweep consists of 120 synthetic pairs, two ground-truth response conditions, eight limits and three policies: 144 comparison rows. They are repeated comparisons of a controlled fixture, not independent incidents, and not a production performance benchmark.

## 7. How to reproduce safely
Install Node.js and Python if needed. Work only in your own repository and isolated environment. From projects/01-network-investigation:
```sh
python -m venv .venv
# Activate the environment using your OS-specific command.
python -m pip install -r requirements.txt
node experiment.cjs generated
python validate.py generated
python coverage_bias.py > generated/coverage-results.json
python review_oracle.py generated/coverage-results.json
```
The dependency install may contact a package index; the experiments themselves require no network. Expected: six pilot assertions and three malformed captures rejected; 14 validator scenarios and five additional assertions; six capture hashes; 144 unique rows checked by the oracle. Compare the parsed JSON values with evidence/. Do not claim you ran anything until you have personally seen the outputs.

Optional GUI exercise: open generated/baseline.pcap and generated/snaplen_60.pcap using Wireshark. Compare frame.len, frame.cap_len, dns.id and dns.flags.response. At a finite SnapLen, Wireshark may report partial or malformed dissection; record the actual version and result rather than assuming what the UI will show. No live capture or third-party scanning is required. Wireshark was not executed during the AI review.

## 8. What an analyst should do differently
Check capture quality first; separate observed pairs from missing, ambiguous and unclassifiable evidence; report per-cohort coverage and explicit unknowns; use question identity to reduce incorrect associations; corroborate suspected outage using authorised resolver or client logs. Never describe a matched message as a successful application transaction without additional evidence.

## 9. Interview questions and answer checkpoints
1. What is DNS? Explain queries, replies, A and TXT records.
2. What is PCAP and SnapLen? Explain captured vs original bytes and TC flag.
3. Why does 60-byte capture produce 0 vs 20 matches? Explain the different evidence requirements, not service failure.
4. Why is a transaction ID insufficient? Explain endpoint/question identity and ambiguity.
5. How did 75% become 37.5%? Calculate 90/120 vs 30/80 and explain the missing cohort.
6. Why not report long A traffic as 0%? No visible query denominator.
7. How do you know the result is repeatable? Explain deterministic fixtures, hashes, separate decoder, assertions and oracle.
8. What does the project not prove? No new vulnerability, no production benchmark, no successful application delivery, no universal capture threshold.
9. What would you change for real deployment? Authorised ground truth or corroboration, variable link types, TCP/IPv6, retries, clock quality and real workload validation.
10. What did you personally contribute? Answer honestly. The current technical design, implementation and review were AI-assisted. Record your own reproduction, explanations, improvements and review separately.

## 10. Completion exercise
Before using this as a completed personal CV achievement: reproduce the results; calculate the main comparison without AI; explain each ADR and one limitation; inspect the PCAPs in an independent tool if available; document your own contribution and demonstrate it to a reviewer. A detailed guide is not proof of understanding. No personal execution or oral assessment is claimed yet.

## References
RFC 1035, RFC 5452 section 9.1, Wireshark SnapLen documentation and the source register in sources.md.
