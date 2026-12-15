# Predefined fixture checks

| Scenario | Expected observation |
| --- | --- |
| Complete capture | 40 records; 20 matched pairs under both policies |
| Four missing response records | 36 records; 16 matched, 4 query-only under both |
| Four exact duplicate response records | 44 records; 4 duplicate records; 20 matched |
| SnapLen 60 | 20 truncated responses; header policy 20 matched; complete-record policy 0 matched and 20 query-only |
| SnapLen 30 | 40 truncated and unclassifiable records; neither policy can pair |
| Reverse record order | 39 adjacent timestamp reversals; set-based matching unchanged |

Malformed inputs: reject missing global header, incomplete last record, and record claiming an invalid captured length.

Acceptance gate: all six scenario assertions and three malformed cases pass; evidence and code agree. Before final publication independently inspect captures in Wireshark/TShark; test mixed traffic, repeated IDs, retries, and timing boundaries; document version and hashes; have Maaz reproduce and explain findings. The pilot checks alone do not satisfy final acceptance.
