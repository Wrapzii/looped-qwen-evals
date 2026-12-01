"""Hidden spec suite for confy (22 checks). Prints one JSON line: score = fraction passed."""
import importlib
import json
import os
import sys
import tempfile

W = sys.argv[1]
sys.path.insert(0, W)
try:
    confy = importlib.import_module("confy")
except Exception as e:
    print(json.dumps({"score": 0.0, "notes": f"import failed: {type(e).__name__}: {e}"}))
    sys.exit(0)

CASES = []


def case(fn):
    CASES.append(fn)
    return fn


def files(d, spec):
    for name, text in spec.items():
        p = os.path.join(d, name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
    return os.path.join(d, next(iter(spec)))


def ok(spec, want):
    with tempfile.TemporaryDirectory() as d:
        got = confy.load(files(d, spec))
        assert got == want, f"got {got!r}"


def err(spec, word, extra=None):
    with tempfile.TemporaryDirectory() as d:
        p = files(d, spec)
        try:
            confy.load(p)
        except confy.ConfigError as e:
            msg = str(e)
            assert word in msg, f"message {msg!r} lacks {word!r}"
            if extra:
                x = extra(p)
                assert x in msg, f"message {msg!r} lacks {x!r}"
            return
        except RecursionError:
            raise AssertionError("RecursionError instead of ConfigError")
        raise AssertionError("no ConfigError raised")


@case
def basics():
    ok({"a.conf": "# c\n[db]\nhost = localhost\nport=5432\n\n[app]\nname = demo app\n"},
       {"db": {"host": "localhost", "port": "5432"}, "app": {"name": "demo app"}})


@case
def inline_hash_is_value():
    ok({"a.conf": "[s]\na = b # c\n  ; indented comment\n\t# tab comment\n"}, {"s": {"a": "b # c"}})


@case
def equals_and_empty_values():
    ok({"a.conf": "[s]\nu = a=b=c\ne =\n"}, {"s": {"u": "a=b=c", "e": ""}})


@case
def sections_merge_and_override():
    ok({"a.conf": "[s]\na=1\n[t]\n[s]\na=2\nb=3\n"}, {"s": {"a": "2", "b": "3"}, "t": {}})


@case
def trimmed_names():
    ok({"a.conf": "[  s  ]\n   key   =   v  \n"}, {"s": {"key": "v"}})


@case
def key_before_section():
    err({"a.conf": "a = 1\n[s]\n"}, "section")


@case
def syntax_line_number():
    err({"x.conf": "[s]\na=1\n\nbogus line\n"}, "syntax", lambda p: os.path.basename(p) + ":4")


@case
def include_relative_nested():
    ok({"main.conf": "@include sub/a.conf\n", "sub/a.conf": "@include b.conf\n[a]\nk=1\n", "sub/b.conf": "[b]\nk=2\n"},
       {"a": {"k": "1"}, "b": {"k": "2"}})


@case
def include_keeps_current_section():
    ok({"main.conf": "[s]\n@include inc.conf\nk = v\n", "inc.conf": "[t]\nx=1\n"}, {"s": {"k": "v"}, "t": {"x": "1"}})


@case
def included_file_starts_without_section():
    err({"main.conf": "[s]\n@include inc.conf\n", "inc.conf": "k = v\n"}, "section")


@case
def include_override_order():
    ok({"main.conf": "[s]\na=1\n@include i.conf\n[t]\n@include j.conf\n[s]\nb=1\n", "i.conf": "[s]\na=2\nb=2\n",
        "j.conf": "[s]\nb=3\n"}, {"s": {"a": "2", "b": "1"}, "t": {}})


@case
def include_missing():
    err({"main.conf": "@include nope.conf\n"}, "missing")


@case
def include_cycle():
    err({"a.conf": "@include b.conf\n", "b.conf": "[x]\n@include a.conf\n"}, "cycle")


@case
def include_twice_is_not_a_cycle():
    ok({"main.conf": "@include a.conf\n@include a.conf\n", "a.conf": "[a]\nk=1\n"}, {"a": {"k": "1"}})


@case
def interpolation_chain_cross_section():
    ok({"a.conf": "[s]\na = <${b}>\nb = ${t:c}!\n[t]\nc = ${d}\nd = deep\n"},
       {"s": {"a": "<deep!>", "b": "deep!"}, "t": {"c": "deep", "d": "deep"}})


@case
def dollar_rules():
    ok({"a.conf": "[s]\nx = 1\na = $$\nb = $x and cost $5\nc = ${unclosed\nd = $${x}\ne = $$$${x}\n"},
       {"s": {"x": "1", "a": "$", "b": "$x and cost $5", "c": "${unclosed", "d": "${x}", "e": "$${x}"}})


@case
def no_rescan_of_inserted_text():
    ok({"a.conf": "[s]\nx = 1\na = $${x}\nb = ${a}\n"}, {"s": {"x": "1", "a": "${x}", "b": "${x}"}})


@case
def undefined_key_and_section():
    err({"a.conf": "[s]\na = ${nope}\n"}, "undefined")
    err({"a.conf": "[s]\na = ${zz:a}\n"}, "undefined")


@case
def interpolation_cycle():
    err({"a.conf": "[s]\na = ${b}\nb = ${t:c}\n[t]\nc = ${s:a}\n"}, "cycle")
    err({"a.conf": "[s]\na = x${a}\n"}, "cycle")


@case
def final_values_used():
    ok({"main.conf": "[s]\na = ${b}\nb = 1\nb = 2\n@include i.conf\n", "i.conf": "[s]\nb = 3\n"}, {"s": {"a": "3", "b": "3"}})


@case
def diamond_is_not_a_cycle():
    ok({"a.conf": "[s]\na = ${b}${c}\nb = ${d}\nc = ${d}\nd = x\n"}, {"s": {"a": "xx", "b": "x", "c": "x", "d": "x"}})


@case
def errors_are_config_errors():
    assert issubclass(confy.ConfigError, Exception)
    with tempfile.TemporaryDirectory() as d:
        try:
            confy.load(os.path.join(d, "absent.conf"))
        except confy.ConfigError:
            pass
        else:
            raise AssertionError("loading a missing top-level file must raise ConfigError")


res, notes = {}, []
for c in CASES:
    try:
        c()
        res[c.__name__] = True
    except Exception as e:
        res[c.__name__] = False
        notes.append(f"{c.__name__}: {type(e).__name__}: {str(e)[:120]}")
print(json.dumps({"score": round(sum(res.values()) / len(res), 4), "passed": sum(res.values()), "of": len(res),
                  "points": res, "notes": "; ".join(notes)[:700]}))
