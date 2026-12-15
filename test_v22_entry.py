"""Regression test for the standalone V22 HTTP entry; no listening port required."""
import io
import os
import tempfile
import unittest
from pathlib import Path

_tmp = tempfile.TemporaryDirectory()
os.environ["MW_DB"] = str(Path(_tmp.name) / "test.sqlite3")
import server

class Probe:
    do_GET = server.Handler.do_GET
    def __init__(self, path):
        self.path = path
        self.wfile = io.BytesIO()
        self.headers_out = {}
    def send_response(self, code):
        self.code = code
    def send_header(self, name, value):
        self.headers_out[name] = value
    def end_headers(self):
        pass
    def send_error(self, code):
        self.code = code
    def api(self, method):
        self.called_api = method

class EntryTests(unittest.TestCase):
    def test_v22(self):
        original = (server.ROOT / "Mentor-Wars-V22.html").read_bytes()
        self.assertIn(b"const KEY='mw-season39';", original)
        expected = original.replace(b"const KEY='mw-season39';",b"const KEY='mw-season39-v22';",1).replace(b"'mentorWarsMentorName'",b"'mentorWarsMentorName-v22'")
        for path in ("/v22", "/v22/", "/Mentor-Wars-V22.html", "/v22?x=1"):
            h=Probe(path);h.do_GET()
            self.assertEqual(h.code,200)
            self.assertEqual(h.wfile.getvalue(),expected)
            self.assertEqual(h.headers_out["Content-Length"],str(len(expected)))
            self.assertEqual(h.headers_out["Content-Type"],"text/html; charset=utf-8")
            self.assertEqual(h.headers_out["Cache-Control"],"no-store")
        self.assertEqual((server.ROOT / "Mentor-Wars-V22.html").read_bytes(),original)
    def test_existing_routes(self):
        for path,filename in (("/","index.html"),("/index.html","index.html"),("/multiplayer.js","multiplayer.js")):
            h=Probe(path);h.do_GET()
            self.assertEqual(h.code,200)
            self.assertEqual(h.wfile.getvalue(),(server.ROOT/filename).read_bytes())
        h=Probe("/api/state?room=ABC");h.do_GET()
        self.assertEqual(h.called_api,"GET")
        h=Probe("/missing");h.do_GET();self.assertEqual(h.code,404)
        h=Probe("/../../rooms.sqlite3");h.do_GET();self.assertEqual(h.code,404)

if __name__=="__main__":
    unittest.main(verbosity=2)
