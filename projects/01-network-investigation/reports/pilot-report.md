# Pilot report — 2026-12-15

Execution: pure JavaScript fixture generation and analysis function, run in the assistant's tool environment. Six scenario assertions and three malformed-file rejection checks passed. The Node filesystem wrapper and independent Wireshark/TShark check are not executed here.

| Condition | Header matched | Complete-record matched | Unclassified |
| --- | ---: | ---: | ---: |
| Baseline | 20 | 20 | 0 |
| Four missing responses | 16 | 16 | 0 |
| Four exact duplicates | 20 | 20 | 0 |
| SnapLen 60 | 20 | 0 | 0 |
| SnapLen 30 | 0 | 0 | 40 |
| Reverse record order | 20 | 20 | 0 |

The complete-record policy can mislead if query-only is interpreted as server failure. Header-level pairing can retain transaction evidence under some truncation, but cannot establish application success or answer integrity. A missing response in a single observation is not proof that the response was never sent.

## Critical limitations

The generator and analyser share assumptions and are not independent validation. IPv4 without options, UDP, fixed lab DNS shape and unique IDs only; no fragmentation, retries, encryption, mixed traffic, full DNS message validation or ID reuse. The exact-duplicate rule may not generalise to retransmissions or different capture timestamps. Reversing file records is not a clock skew experiment. No timing inference is made. The pilot is a controlled demonstration, not a claim of novelty or operational accuracy.

Historical next steps: execute the Node wrapper and broaden validation. See the final investigation and release review for subsequent results and remaining external-validation limitations.
