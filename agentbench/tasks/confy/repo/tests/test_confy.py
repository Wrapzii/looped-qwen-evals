import os
import tempfile
import unittest

import confy


def write(d, name, text):
    p = os.path.join(d, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        f.write(text)
    return p


class TestBasics(unittest.TestCase):
    def test_sections_and_values(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, "a.conf", "# comment\n[db]\nhost = localhost\nport=5432\n\n[app]\nname = demo app\n")
            self.assertEqual(confy.load(p), {"db": {"host": "localhost", "port": "5432"}, "app": {"name": "demo app"}})

    def test_interpolation(self):
        with tempfile.TemporaryDirectory() as d:
            p = write(d, "a.conf", "[db]\nhost = h\nurl = pg://${host}:${app:port}\n[app]\nport = 1\n")
            self.assertEqual(confy.load(p)["db"]["url"], "pg://h:1")

    def test_include(self):
        with tempfile.TemporaryDirectory() as d:
            write(d, "conf.d/base.conf", "[db]\nhost = base\n")
            p = write(d, "main.conf", "@include conf.d/base.conf\n[db]\nport = 2\n")
            self.assertEqual(confy.load(p), {"db": {"host": "base", "port": "2"}})


if __name__ == "__main__":
    unittest.main()
