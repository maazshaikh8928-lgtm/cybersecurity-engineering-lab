"""Independent offline PCAP/DNS validation; no sockets or live captures."""
import collections
import hashlib
import json
import pathlib
import struct
import sys

import dns
import dns.exception
import dns.message


def records(data):
    magic, major, minor, _, _, snap, link = struct.unpack_from('<IHHIIII', data)
    if (magic, major, minor, link) != (0xa1b2c3d4, 2, 4, 101):
        raise ValueError('unsupported capture')
    pos = 24
    while pos < len(data):
        sec, us, cap, orig = struct.unpack_from('<IIII', data, pos)
        pos += 16
        if us >= 1000000 or cap > min(snap, orig) or pos + cap > len(data):
            raise ValueError('invalid record')
        yield (sec * 1000000 + us, orig, data[pos:pos + cap])
        pos += cap


def inspect(rows):
    groups = {k: collections.defaultdict(lambda: [[], []]) for k in ('header', 'question', 'full')}
    seen = set()
    m = dict(records=0, duplicates=0, truncated=0, unclassified=0,
             non_dns=0, complete_dns=0, protocol_tc=0, reversals=0)
    last = -1
    for t, orig, p in rows:
        m['records'] += 1
        m['reversals'] += int(t < last)
        last = t
        m['truncated'] += int(len(p) < orig)
        if (t, orig, p) in seen:
            m['duplicates'] += 1
            continue
        seen.add((t, orig, p))
        if len(p) < 28 or p[0] != 0x45 or p[9] != 17:
            m['unclassified'] += 1
            continue
        if struct.unpack_from('!H', p, 2)[0] != orig or struct.unpack_from('!H', p, 24)[0] != orig - 20:
            m['unclassified'] += 1
            continue
        sp, dp = struct.unpack_from('!HH', p, 20)
        if 53 not in (sp, dp):
            m['non_dns'] += 1
            continue
        if len(p) < 40:
            m['unclassified'] += 1
            continue
        ident, flags = struct.unpack_from('!HH', p, 28)
        qr = int(bool(flags & 0x8000))
        if (sp if qr else dp) != 53:
            m['unclassified'] += 1
            continue
        m['protocol_tc'] += int(bool(flags & 0x0200))
        src, dst = p[12:16], p[16:20]
        key = (dst, dp, src, sp, ident) if qr else (src, sp, dst, dp, ident)
        groups['header'][key][qr].append(t)
        try:
            q = dns.message.from_wire(p[28:], question_only=True)
            if len(q.question) != 1:
                continue
            question = q.question[0]
            qkey = key + (question.name.canonicalize(), question.rdtype, question.rdclass)
            groups['question'][qkey][qr].append(t)
            if len(p) == orig:
                dns.message.from_wire(p[28:])
                m['complete_dns'] += 1
                groups['full'][qkey][qr].append(t)
        except dns.exception.DNSException:
            continue
    for policy, entries in groups.items():
        counts = dict(matched=0, query_only=0, response_only=0, ambiguous=0, outside_window=0)
        for q, r in entries.values():
            if len(q) > 1 or len(r) > 1:
                counts['ambiguous'] += 1
            elif not r:
                counts['query_only'] += 1
            elif not q:
                counts['response_only'] += 1
            elif not 0 <= r[0] - q[0] <= 2000:
                counts['outside_window'] += 1
            else:
                counts['matched'] += 1
        m[policy] = counts
    return m


def change(row, offset, data, dt=0):
    t, orig, p = row
    return (t + dt, orig, p[:offset] + data + p[offset + len(data):])


def main(folder):
    folder = pathlib.Path(folder)
    cases = {p.stem: list(records(p.read_bytes())) for p in sorted(folder.glob('*.pcap'))}
    hashes = {p.stem: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.glob('*.pcap'))}
    if hashes != json.loads((folder / 'sha256.json').read_text()):
        raise AssertionError('hash mismatch')
    base = cases['baseline']
    q, r = base[:2]
    # Only offline synthetic record transformations; do not send any packet.
    cases.update({
        'mixed_udp': base + [change(q, 22, struct.pack('!H', 54), dt=30000)],
        'same_id_different_ports': base[:2] + [change(x, 28, q[2][28:30]) for x in base[2:4]],
        'same_key_different_question': base[:2] + [change(x, 41, b'xyz', dt=1000) for x in (q, r)],
        'retry_same_question': base[:2] + [(q[0] + 10, q[1], q[2])],
        'late_response': [q, (r[0] + 3000, r[1], r[2])],
        'response_before_query': [q, (q[0] - 1, r[1], r[2])],
        'dns_tc_not_capture_truncation': [q, change(r, 30, bytes([r[2][30] | 2]))],
        'mismatched_question': [q, change(r, 41, b'xyz')],
    })
    result = {name: inspect(rows) for name, rows in cases.items()}
    expected = {
        # header matched, question matched, full matched, truncated, ambiguous header, outside-window header
        'baseline': (20,20,20,0,0,0), 'four_missing_responses': (16,16,16,0,0,0),
        'four_duplicate_responses': (20,20,20,0,0,0), 'snaplen_60': (20,20,0,20,0,0),
        'snaplen_30': (0,0,0,40,0,0), 'reverse_record_order': (20,20,20,0,0,0),
        'mixed_udp': (20,20,20,0,0,0), 'same_id_different_ports': (2,2,2,0,0,0),
        'same_key_different_question': (0,2,2,0,1,0), 'retry_same_question': (0,0,0,0,1,0),
        'late_response': (0,0,0,0,0,1), 'response_before_query': (0,0,0,0,0,1),
        'dns_tc_not_capture_truncation': (1,1,1,0,0,0), 'mismatched_question': (1,0,0,0,0,0),
    }
    for name, values in expected.items():
        v = result[name]
        actual = (v['header']['matched'], v['question']['matched'], v['full']['matched'],
                  v['truncated'], v['header']['ambiguous'], v['header']['outside_window'])
        if actual != values:
            raise AssertionError((name, actual, values))
    assert result['mixed_udp']['non_dns'] == 1
    assert result['dns_tc_not_capture_truncation']['protocol_tc'] == 1
    assert result['four_duplicate_responses']['duplicates'] == 4
    assert result['snaplen_30']['unclassified'] == 40
    assert result['reverse_record_order']['reversals'] == 39
    print(json.dumps({'python': sys.version.split()[0], 'dnspython': dns.__version__,
                      'capture_hashes': hashes, 'scenarios_passed': len(expected),
                      'additional_assertions_passed': 5, 'results': result}, indent=2))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'generated')
