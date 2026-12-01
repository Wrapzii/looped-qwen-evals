import itertools, types
import eventlog as E

TEXT = """# header
2026-01-02T03:04:05 INFO api: started
  port=80
2026-01-02T03:04:06 WARN db.pool: slow
garbage line
\tstill slow

2026-01-02T03:04:07 ERROR api: boom
"""


def test_is_generator():
    assert isinstance(E.iter_events([]), types.GeneratorType)

def test_same_events():
    got = list(E.iter_events(TEXT.splitlines()))
    want = []
    E.parse_events(TEXT, want.append)
    assert got == want and len(got) == 3

def test_fields():
    a, b, c = E.iter_events(TEXT.splitlines())
    assert (a.message, a.lineno) == ("started\nport=80", 2)
    assert b.message == "slow\nstill slow" and b.source == "db.pool" and c.level == "ERROR"

def test_errors_list():
    errs = []
    list(E.iter_events(TEXT.splitlines(), errors=errs))
    assert errs == [(5, "garbage line")]

def test_orphan_continuation_error():
    errs = []
    assert list(E.iter_events(["  orphan", "2026-01-02T03:04:05 INFO x: y"], errors=errs))[0].lineno == 2
    assert errs == [(1, "  orphan")]

def test_any_iterable_with_newlines():
    f = iter(["2026-01-02T03:04:05 INFO x: a\n", "  b\n"])
    (ev,) = E.iter_events(f)
    assert ev.message == "a\nb"

def test_infinite_lazy():
    def gen():
        i = 0
        while True:
            yield f"2026-01-02T03:04:{i % 60:02d} INFO s{i}: m"
            i += 1
    first = list(itertools.islice(E.iter_events(gen()), 3))
    assert [e.source for e in first] == ["s0", "s1", "s2"]

def test_reads_minimal_input():
    consumed = []
    def gen():
        for i, l in enumerate(["2026-01-02T03:04:05 INFO a: 1", "  more", "2026-01-02T03:04:06 INFO b: 2", "BOOM"]):
            consumed.append(i)
            yield l
    it = E.iter_events(gen())
    next(it)
    assert consumed == [0, 1, 2]

def test_parse_events_callbacks():
    errs, evs = [], []
    n = E.parse_events(TEXT, evs.append, lambda ln, l: errs.append(ln))
    assert n == 3 and errs == [5]

def test_parse_events_no_error_cb():
    assert E.parse_events("bad\n2026-01-02T03:04:05 DEBUG k: v", lambda e: None) == 1
