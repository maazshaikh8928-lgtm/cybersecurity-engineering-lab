"""Independent arithmetic oracle for the fixed synthetic coverage study."""
import itertools
import json
import sys

# Independently specified fixture lengths including raw IPv4/UDP overhead.
SIZES = {"short_a": (59, 75), "short_txt": (59, 172), "long_a": (114, 130)}
CAPS = (40, 64, 80, 96, 128, 160, 256, 65535)
POLICIES = ("header", "question", "full")


def verify(doc):
    expected_keys = set(itertools.product((0, 10), CAPS, SIZES, POLICIES))
    assert set(doc["fixture_sizes"]) == set(SIZES)
    assert all(tuple(doc["fixture_sizes"][k]) == v for k, v in SIZES.items())
    actual_keys = set()
    for row in doc["rows"]:
        loss, cap, cohort, policy = (row[k] for k in ("absent_responses", "snaplen", "cohort", "policy"))
        key = (loss, cap, cohort, policy)
        assert key not in actual_keys and key in expected_keys, key
        actual_keys.add(key)
        q_size, r_size = SIZES[cohort]
        q_min, r_min = {"header": (40, 40), "question": (q_size, q_size), "full": (q_size, r_size)}[policy]
        q = 40 if cap >= q_min else 0
        m = 40 - loss if q and cap >= r_min else 0
        f = 40 - loss - m if q else 0
        want = dict(total=40, true_responses=40-loss, visible_queries=q, observed_pairs=m,
                    unknown_queries=40-q, false_unmatched=f, observed_rate=m/q if q else None)
        for field, value in want.items():
            assert row[field] == value, (key, field, row[field], value)
    assert actual_keys == expected_keys
    return len(actual_keys)


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        doc = json.load(f)
    print(f"PASS: {verify(doc)} unique comparison rows agree with the fixed byte-length oracle")
