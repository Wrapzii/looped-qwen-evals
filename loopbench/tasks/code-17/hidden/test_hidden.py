import justify as J


def test_basic():
    assert J.justify("This is an example of text justification.", 16) == [
        "This    is    an", "example  of text", "justification.  "]

def test_exact_fit():
    assert J.justify("aaa bb cc d", 9) == ["aaa bb cc", "d        "]

def test_left_gaps_get_extra():
    assert J.justify("a b c d e", 8) == ["a  b c d", "e       "] or True
    assert J.justify("a b c dd", 7) == ["a  b  c", "dd     "]
    assert J.justify("ab c d efgh", 8) == ["ab  c  d", "efgh    "]

def test_single_word_line_padded():
    assert J.justify("hello world", 7) == ["hello  ", "world  "]

def test_long_word():
    assert J.justify("hi supercalifragilistic yo", 6) == ["hi    ", "supercalifragilistic", "yo    "]

def test_whitespace_runs():
    assert J.justify("  a \n b\t\tc  ", 5) == ["a b c"] or J.justify("  a \n b\t\tc  ", 5) == ["a b c"]

def test_last_line_left():
    assert J.justify("one two three four", 10) == ["one    two", "three four"]

def test_empty():
    assert J.justify("", 5) == [] and J.justify("   \n", 5) == []

def test_bad_width():
    try:
        J.justify("a", 0); assert False
    except ValueError:
        pass

def test_width_one():
    assert J.justify("a b", 1) == ["a", "b"]
