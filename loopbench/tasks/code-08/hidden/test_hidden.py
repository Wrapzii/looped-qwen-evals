import csvlite as C


def err(line, delim=","):
    try:
        C.split_line(line, delim)
    except C.CSVError as e:
        return e
    raise AssertionError("no error")


def test_quoted_delim():
    assert C.split_line('a,"b,c",d') == ["a", "b,c", "d"]

def test_doubled_quotes():
    assert C.split_line('"say ""hi""",x') == ['say "hi"', "x"]

def test_trailing_empty():
    assert C.split_line("a,b,") == ["a", "b", ""] and C.split_line(",") == ["", ""]

def test_empty_line():
    assert C.split_line("") == [""]

def test_empty_quoted():
    assert C.split_line('"",a,""') == ["", "a", ""]

def test_ws_around_quoted():
    assert C.split_line('a,  "b" ,c') == ["a", "b", "c"]

def test_ws_unquoted_kept():
    assert C.split_line(" a , b") == [" a ", " b"]

def test_unterminated_col():
    assert err('x,"abc').col == 2

def test_junk_after_quote_col():
    assert err('"ab"c,d').col == 4

def test_other_delim():
    assert C.split_line('a;"b;c";', ";") == ["a", "b;c", ""]

def test_header_dedupe():
    r = C.read_records(["a,b,a,a", "1,2,3,4"])
    assert r == [{"a": "1", "b": "2", "a_2": "3", "a_3": "4"}]

def test_short_rows_padded():
    assert C.read_records(["x,y,z", "1", "", "1,2,3"]) == [{"x": "1", "y": None, "z": None}, {"x": "1", "y": "2", "z": "3"}]

def test_long_row_raises():
    try:
        C.read_records(["x", "1,2"])
        assert False
    except C.CSVError:
        pass

def test_empty_input():
    assert C.read_records([]) == []
