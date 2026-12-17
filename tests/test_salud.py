import os
import time
import threading
import unittest
import urllib.request
import urllib.error
import json
from http.server import HTTPServer
from app.main import Manejador


class TestSaludMantenimiento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 8081), Manejador)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.2)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_salud_activo(self):
        os.environ["MAINTENANCE_MODE"] = "false"
        url = "http://127.0.0.1:8081/salud"
        with urllib.request.urlopen(url) as response:
            self.assertEqual(response.status, 200)
            body = json.loads(response.read().decode("utf-8"))
            self.assertEqual(body.get("estado"), "activo")

    def test_salud_mantenimiento(self):
        os.environ["MAINTENANCE_MODE"] = "true"
        url = "http://127.0.0.1:8081/salud"
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(url)
        self.assertEqual(ctx.exception.code, 503)
        body = json.loads(ctx.exception.read().decode("utf-8"))
        self.assertEqual(body.get("estado"), "mantenimiento")

    def tearDown(self):
        os.environ.pop("MAINTENANCE_MODE", None)


if __name__ == "__main__":
    unittest.main()
