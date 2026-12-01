import textbuf as T


def typed(b, s):
    for ch in s:
        b.insert(ch)


def test_basic_undo_redo():
    b = T.TextBuffer("ab")
    b.insert("XYZ")
    assert b.undo() and (b.text, b.cursor) == ("ab", 2)
    assert b.redo() and (b.text, b.cursor) == ("abXYZ", 5)
    assert not b.redo()

def test_nothing_to_undo():
    assert T.TextBuffer("x").undo() is False

def test_typing_coalesces_until_space():
    b = T.TextBuffer()
    typed(b, "hello world")
    b.undo()
    assert b.text == "hello "
    b.undo()
    assert b.text == "" and not b.undo()

def test_newline_ends_group():
    b = T.TextBuffer()
    typed(b, "ab\ncd")
    b.undo(); assert b.text == "ab\n"
    b.undo(); assert b.text == ""

def test_move_breaks_coalescing_and_is_not_undoable():
    b = T.TextBuffer("--")
    typed(b, "ab"); b.move(0); typed(b, "cd")
    assert b.text == "cd--ab"
    b.undo(); assert (b.text, b.cursor) == ("--ab", 0)
    b.undo(); assert (b.text, b.cursor) == ("--", 2)

def test_multichar_insert_own_group():
    b = T.TextBuffer()
    typed(b, "ab"); b.insert("CD"); typed(b, "e")
    b.undo(); assert b.text == "abCD"
    b.undo(); assert b.text == "ab"

def test_delete_groups():
    b = T.TextBuffer("hello")
    b.delete(); b.delete(2)
    assert b.text == "he"
    b.undo(); assert (b.text, b.cursor) == ("hell", 4)
    b.undo(); assert (b.text, b.cursor) == ("hello", 5)

def test_new_edit_clears_redo():
    b = T.TextBuffer()
    b.insert("abc"); b.undo(); b.insert("z")
    assert not b.redo() and b.text == "z"

def test_replace_all_undo():
    b = T.TextBuffer("a-b-c")
    b.move(1)
    assert b.replace_all("-", "+") == 2
    b.undo()
    assert (b.text, b.cursor) == ("a-b-c", 1)

def test_explicit_group_nested():
    b = T.TextBuffer("x")
    b.begin_group(); b.insert("1"); b.begin_group(); b.delete(); b.insert("23"); b.end_group(); typed(b, "4"); b.end_group()
    assert b.text == "x234"
    b.undo(); assert (b.text, b.cursor) == ("x", 1)
    b.redo(); assert (b.text, b.cursor) == ("x234", 4)

def test_group_does_not_coalesce_with_outside():
    b = T.TextBuffer()
    typed(b, "ab"); b.begin_group(); typed(b, "cd"); b.end_group(); typed(b, "ef")
    b.undo(); assert b.text == "abcd"
    b.undo(); assert b.text == "ab"

def test_undo_ends_typing_group():
    b = T.TextBuffer()
    typed(b, "ab"); b.undo(); typed(b, "cd"); b.undo()
    assert b.text == "" and b.redo() and b.text == "cd"

def test_multi_redo_chain():
    b = T.TextBuffer()
    b.insert("A"); b.insert(" "); b.insert("BB"); b.delete()
    while b.undo():
        pass
    assert b.text == ""
    seq = []
    while b.redo():
        seq.append(b.text)
    assert seq == ["A ", "A BB", "A B"]
