"""Offline DNS evidence-coverage study. No network activity or live data."""
import json
import sys
import dns
import dns.message
import dns.rrset
import dns.exception

# Fixed raw IPv4 + UDP header overhead; no Ethernet, IP options or EDNS.
OVERHEAD = 28
CAPS = (40, 64, 80, 96, 128, 160, 256, 65535)
COHORTS = ('short_a', 'short_txt', 'long_a')
N = 40


def fixture(cohort, i):
    label = f'lab{i:02d}' if cohort != 'long_a' else f'lab{i:02d}' + 'x' * 55
    q = dns.message.make_query(label + '.example.', 'TXT' if cohort == 'short_txt' else 'A', id=i)
    r = dns.message.make_response(q)
    answer = '"' + 'z' * 100 + '"' if cohort == 'short_txt' else '198.51.100.8'
    r.answer.append(dns.rrset.from_text(q.question[0].name, 60, 'IN', q.question[0].rdtype, answer))
    return q.to_wire(), r.to_wire()


def visible(wire, cap, policy):
    if wire is None:
        return False
    data = wire[:max(0, cap - OVERHEAD)]
    if policy == 'header':
        return len(data) >= 12
    if policy == 'full' and len(data) != len(wire):
        return False
    try:
        m = dns.message.from_wire(data, question_only=(policy == 'question'))
        return len(m.question) == 1
    except dns.exception.DNSException:
        return False


def run():
    rows = []
    fixtures = {c: [fixture(c, i) for i in range(N)] for c in COHORTS}
    sizes = {c: [OVERHEAD + len(x) for x in fixtures[c][0]] for c in COHORTS}
    for loss in (0, 10):
        for cap in CAPS:
            for c in COHORTS:
                for policy in ('header', 'question', 'full'):
                    queries = matches = unknown_queries = false_unmatched = 0
                    for i, (q, r) in enumerate(fixtures[c]):
                        # Known fixture truth: first `loss` replies absent, all others present.
                        reply = None if i < loss else r
                        if not visible(q, cap, policy):
                            unknown_queries += 1
                            continue
                        queries += 1
                        if visible(reply, cap, policy):
                            matches += 1
                        elif reply is not None:
                            false_unmatched += 1
                    rows.append(dict(absent_responses=loss, snaplen=cap, cohort=c, policy=policy,
                                     total=N, true_responses=N-loss, visible_queries=queries,
                                     observed_pairs=matches, unknown_queries=unknown_queries,
                                     false_unmatched=false_unmatched,
                                     observed_rate=matches/queries if queries else None))
    # Invariants: counts conserved, no fabricated matches, monotonic coverage, full capture agrees with truth.
    for r in rows:
        assert r['visible_queries'] + r['unknown_queries'] == N
        assert 0 <= r['observed_pairs'] <= min(r['visible_queries'], r['true_responses'])
        assert r['false_unmatched'] <= r['visible_queries'] - r['observed_pairs']
        if r['snaplen'] == 65535:
            assert r['visible_queries'] == N and r['observed_pairs'] == r['true_responses']
    for loss in (0, 10):
        for c in COHORTS:
            for policy in ('header', 'question', 'full'):
                selected = [r for r in rows if (r['absent_responses'], r['cohort'], r['policy']) == (loss,c,policy)]
                for key in ('visible_queries','observed_pairs'):
                    values = [r[key] for r in selected]
                    assert values == sorted(values)
    # Predefined focal comparison: 96-byte cap; 75% underlying response rate for all cohorts.
    focal = { (r['cohort'],r['policy']): r for r in rows if r['absent_responses']==10 and r['snaplen']==96 }
    assert [focal[c,'full']['observed_pairs'] for c in COHORTS] == [30,0,0]
    assert [focal[c,'question']['observed_pairs'] for c in COHORTS] == [30,30,0]
    assert [focal[c,'header']['observed_pairs'] for c in COHORTS] == [30,30,30]
    assert focal['short_txt','full']['false_unmatched'] == 30
    assert focal['long_a','question']['visible_queries'] == 0
    return dict(python=sys.version.split()[0], dnspython=dns.__version__, fixture_sizes=sizes, rows=rows)


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
