import inifile as I


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False


def test_quoted_semicolon():
    d = I.parse('motd = "hello ; world"  ; greeting')
    assert d["DEFAULT"]["motd"] == "hello ; world"

def test_quoted_hash():
    d = I.parse('[a]\nurl = "http://x/ #frag" # c')
    assert d["a"]["url"] == "http://x/ #frag"

def test_escaped_quote():
    d = I.parse('[a]\nq = "say \\"hi\\" ; ok" ; c')
    assert d["a"]["q"] == 'say "hi" ; ok'

def test_quoted_both_markers():
    assert I.parse('k = "a ; b # c"')["DEFAULT"]["k"] == "a ; b # c"

def test_unquoted_comment_still_stripped():
    d = I.parse("[a]\nx = 5 ; five\ny = a#b")
    assert d["a"]["x"] == "5" and d["a"]["y"] == "a#b"

def test_continuation_basic():
    d = I.parse("[s]\nlines = one\n  two\n\tthree\nk = v")
    assert d["s"]["lines"] == "one\ntwo\nthree" and d["s"]["k"] == "v"

def test_continuation_multiple_sections():
    d = I.parse("[a]\nx = 1\n  2\n[b]\ny = 3\n    4\n")
    assert d["a"]["x"] == "1\n2" and d["b"]["y"] == "3\n4"

def test_continuation_errors():
    assert raises(I.ParseError, lambda: I.parse("[s]\na = 1\n\n  b"))
    assert raises(I.ParseError, lambda: I.parse("[s]\n  orphan"))
    assert raises(I.ParseError, lambda: I.parse("[s]\na = 1\n[t]\n  orphan"))

def test_continuation_in_default_with_interp():
    c = I.Config("base = /srv\n[p]\npaths = ${DEFAULT:base}/a\n  ${DEFAULT:base}/b")
    assert c.get("p", "paths") == "/srv/a\n/srv/b"

def test_regressions():
    assert raises(I.ParseError, lambda: I.parse("[a]\nx=1\nX=2"))
    c = I.Config("[n]\nport = 0x1F\nflag = On")
    assert c.getint("n", "port") == 31 and c.getbool("n", "flag") is True
    assert I.parse("; top\n# hash\n[a]\nk=v") == {"DEFAULT": {}, "a": {"k": "v"}}
