# ADR-0003: Independent protocol decoding
Status: implemented; owner review pending.
Context: shared fixture/analyser assumptions and no Wireshark binary.
Decision: separately implement Python PCAP reader using dnspython 2.8.0; verify hashes. Alternative: self-check only or GUI dissector.
Consequences: established independent DNS parser; custom fixed-format reader and same authoring agent remain limitations. Wireshark/human validation open.
