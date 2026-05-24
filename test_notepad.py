import pytest
import tkinter as tk
from unittest.mock import patch
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from notepad import myNotepad


@pytest.fixture(scope="module")
def root():
    r = tk.Tk()
    r.withdraw()
    yield r
    r.destroy()

@pytest.fixture
def app(root):
    a = myNotepad(root)
    yield a
    a.textArea.delete("1.0", tk.END)
    a.current_file = ""


def test_starts_with_empty_text(app):
    text = app.textArea.get("1.0", "end-1c")
    assert text == ""

def test_title_on_startup(app):
    assert "Untitled" in app.root.title()

def test_current_file_is_empty_string_not_none(app):
    assert app.current_file == ""
    assert app.current_file is not None


def test_new_file_clears_text(app):
    app.textArea.insert("1.0", "some stuff i typed")
    app.new_file()
    assert app.textArea.get("1.0", "end-1c") == ""

def test_new_file_resets_title(app):
    app.root.title("somefile.txt - Notepad")
    app.new_file()
    assert "Untitled" in app.root.title()

def test_new_file_resets_current_file(app):
    app.current_file = "/some/fake/path.txt"
    app.new_file()
    assert app.current_file == ""


def test_actually_write_writes_content(app, tmp_path):
    f = tmp_path / "test.txt"
    app.textArea.insert("1.0", "hello world")
    app.actually_write(str(f))
    assert f.read_text(encoding="utf-8") == "hello world"

def test_actually_write_doesnt_add_extra_newline(app, tmp_path):
    f = tmp_path / "test.txt"
    app.textArea.insert("1.0", "no newline at end")
    app.actually_write(str(f))
    assert not f.read_text(encoding="utf-8").endswith("\n")

def test_save_file_calls_saveas_when_no_file(app):
    app.current_file = ""
    with patch.object(app, "saveAs") as mock_saveas:
        app.save_file()
        mock_saveas.assert_called_once()

def test_save_file_writes_directly_if_file_exists(app, tmp_path):
    f = tmp_path / "existing.txt"
    f.write_text("old content", encoding="utf-8")
    app.current_file = str(f)
    app.textArea.insert("1.0", "new content")
    app.save_file()
    assert f.read_text(encoding="utf-8") == "new content"

def test_actually_write_doesnt_crash_on_bad_path(app):
    try:
        app.actually_write("/this/path/does/not/exist/at/all.txt")
    except Exception:
        pytest.fail("actually_write raised an exception instead of handling it")


def test_open_file_loads_content(app, tmp_path):
    f = tmp_path / "hello.txt"
    f.write_text("loaded from disk", encoding="utf-8")
    with patch("tkinter.filedialog.askopenfilename", return_value=str(f)):
        app.openFile()
    assert app.textArea.get("1.0", "end-1c") == "loaded from disk"

def test_open_file_updates_title(app, tmp_path):
    f = tmp_path / "myfile.txt"
    f.write_text("stuff", encoding="utf-8")
    with patch("tkinter.filedialog.askopenfilename", return_value=str(f)):
        app.openFile()
    assert "myfile.txt" in app.root.title()

def test_open_file_sets_current_file(app, tmp_path):
    f = tmp_path / "track_me.txt"
    f.write_text("x", encoding="utf-8")
    with patch("tkinter.filedialog.askopenfilename", return_value=str(f)):
        app.openFile()
    assert app.current_file == str(f)

def test_open_file_does_nothing_on_cancel(app):
    app.current_file = "/original/path.txt"
    with patch("tkinter.filedialog.askopenfilename", return_value=""):
        app.openFile()
    assert app.current_file == "/original/path.txt"


def test_insert_time_puts_something_in_text(app):
    app.insert_time()
    assert len(app.textArea.get("1.0", "end-1c")) > 0

def test_insert_time_looks_right(app):
    app.insert_time()
    result = app.textArea.get("1.0", "end-1c")
    assert ":" in result
    assert "/" in result

def test_insert_time_at_cursor_not_always_at_start(app):
    app.textArea.insert("1.0", "before ")
    app.textArea.mark_set(tk.INSERT, "end")
    app.insert_time()
    assert app.textArea.get("1.0", "end-1c").startswith("before ")


def test_search_finds_text(app):
    app.textArea.insert("1.0", "the quick brown fox")
    app.textArea.mark_set(tk.INSERT, "1.0")
    pos = app.textArea.search("brown", "1.0", stopindex=tk.END, nocase=True)
    assert pos != ""

def test_search_is_case_insensitive(app):
    app.textArea.insert("1.0", "Hello World")
    pos = app.textArea.search("hello", "1.0", stopindex=tk.END, nocase=True)
    assert pos != ""

def test_search_returns_empty_when_not_found(app):
    app.textArea.insert("1.0", "nothing interesting here")
    pos = app.textArea.search("zzzzz", "1.0", stopindex=tk.END, nocase=True)
    assert pos == ""