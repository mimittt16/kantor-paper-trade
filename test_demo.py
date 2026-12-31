import json
import unittest
from http.client import HTTPConnection
from itertools import product
from threading import Thread

from server import Handler, ThreadingHTTPServer
from simulation import PRICES, START, simulate


class Accounting(unittest.TestCase):
    def test_all_settings(self):
        for size, trigger in product((25, 50, 100), (3, 5, 7)):
            with self.subTest(size=size, trigger=trigger):
                data = simulate(size, trigger)
                curve = data["curve"]
                closed = data["trades"]
                active = data["positions"]
                self.assertEqual(len(curve), 169)
                self.assertAlmostEqual(data["pnl"], sum(t["pnl"] for t in closed + active))
                value = sum(size * t["mark"] / t["entry"] for t in active)
                self.assertAlmostEqual(data["cash"] + value, curve[-1])
                self.assertAlmostEqual(data["winRate"], 100 * sum(t["exit"] > t["entry"] for t in closed) / len(closed))
                worst = max(1 - v / max(curve[:i+1]) for i, v in enumerate(curve))
                self.assertAlmostEqual(data["drawdown"], 100 * worst)
                for i, equity in enumerate(curve):
                    total = START + sum(t["pnl"] for t in closed if t["closed"] <= i)
                    for t in closed + active:
                        if t["opened"] <= i < t.get("closed", 169):
                            total += size * (PRICES[t["coin"]][i] / t["entry"] - 1)
                    self.assertAlmostEqual(equity, total)

    def test_probe(self):
        data = simulate()
        self.assertEqual(data, simulate())
        for t in data["trades"]:
            series = PRICES[t["coin"]]
            self.assertGreaterEqual(t["entry"] / series[t["opened"] - 1], 1.05)
            self.assertLessEqual(t["closed"] - t["opened"], 12)
            change = t["exit"] / t["entry"] - 1
            if t["reason"] == "Timeout":
                self.assertEqual(t["closed"] - t["opened"], 12)
            elif t["reason"] == "Stop":
                self.assertLessEqual(change, -.08)
            else:
                self.assertGreaterEqual(change, .15)


class HTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def request(self, path, expected, method="GET"):
        conn = HTTPConnection(*self.server.server_address, timeout=3)
        self.addCleanup(conn.close)
        conn.request(method, path)
        response = conn.getresponse()
        self.assertEqual(response.status, expected)
        return response.read()

    def test_dashboard(self):
        self.assertIn(b"Momentum probe", self.request("/", 200))
        for path in ("/app.js", "/style.css"):
            self.assertTrue(self.request(path, 200))

    def test_replay(self):
        self.assertEqual(json.loads(self.request("/api/demo?size=25&trigger=7", 200)), simulate(25, 7))
        self.assertEqual(json.loads(self.request("/api/demo", 200)), simulate())

    def test_bounds(self):
        for arg in ("size=0", "trigger=8", "size=25&size=50", "other=1", "size="):
            self.request("/api/demo?" + arg, 400)

    def test_read_only(self):
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            self.request("/api/demo", 501, method)
        for path in ("/server.py", "/../README.md", "/api/order"):
            self.request(path, 404)
