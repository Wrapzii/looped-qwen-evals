import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from graders import auto_grade


def grade(content, tdir):
    return auto_grade(content, tdir)
