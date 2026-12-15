import json
import socketserver
import sys
import unittest
from pathlib import Path
from threading import Thread

for folder in ("safewalk", "credit-risk", "tcp-data-server"):
    sys.path.insert(0, str(Path(__file__).parent / folder))

from experiment import evaluate
from preview import CHART, Handler, request
from routes import STREETS, route


class ReviewTests(unittest.TestCase):
    def test_order_and_budget(self):
        self.assertEqual(evaluate([0, 1, 1], [.1, .8, .9], 1), (1, 1, 1, 1, .5))

    def test_ties_preserve_order(self):
        self.assertEqual(evaluate([0, 1], [.5, .5], 1)[2], 0)

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):
            evaluate([0, 1], [.1, .9], 3)


class RouteTests(unittest.TestCase):
    def test_day_to_night(self):
        for hour, via in [(5, "Square"), (6, "Market"), (17, "Market"), (18, "Square")]:
            path, _, _ = route(STREETS, "Station", "Library", hour, 2)
            self.assertEqual(path[1], via)

    def test_distance_only_reverse(self):
        self.assertEqual(route(STREETS, "Library", "Station", 23, 0)[1:], (450, 450))

    def test_disconnected(self):
        with self.assertRaisesRegex(ValueError, "connected"):
            route(STREETS[1:3], "Station", "Library", 12, 1)


class TransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Handler)
        cls.address = server.server_address
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)

    def test_png_roundtrip(self):
        self.assertEqual(request(self.address, "CHART"), CHART.read_bytes())

    def test_metadata(self):
        self.assertEqual(json.loads(request(self.address, "INFO"))["bytes"], CHART.stat().st_size)

    def test_bad_command(self):
        with self.assertRaisesRegex(ValueError, "Expected"):
            request(self.address, "OTHER")
