import json
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

import requests

import helius
import server


FIRST_WALLET = "1" * 32
SECOND_WALLET = "2" * 32


def sample_report(wallet):
    return {"address": wallet, "holdings": [], "transactions": [], "flows": {}}


class WalletLimitsTest(unittest.TestCase):
    def setUp(self):
        for name, value in (
            ("_cache", {}),
            ("_lookup_starts", server.collections.deque()),
            ("_pending_wallets", set()),
        ):
            patcher = patch.object(server, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_cache_hits_do_not_spend_lookup_budget_and_window_recovers(self):
        with (
            patch.object(server, "MAX_LOOKUPS_PER_WINDOW", 1),
            patch.object(server.time, "monotonic", return_value=100) as clock,
            patch.object(server, "_fetch_wallet_report", side_effect=sample_report) as fetch,
        ):
            server.wallet_report(FIRST_WALLET)
            server.wallet_report(FIRST_WALLET)
            fetch.assert_called_once_with(FIRST_WALLET)

            clock.return_value = 159.5
            with self.assertRaises(server.LookupLimitError) as error:
                server.wallet_report(SECOND_WALLET)
            self.assertEqual(error.exception.retry_after, 1)

            clock.return_value = 160
            self.assertEqual(server.wallet_report(SECOND_WALLET), sample_report(SECOND_WALLET))

    def test_enforces_concurrency_and_releases_slot_on_provider_failure(self):
        started = threading.Event()
        release = threading.Event()
        errors = []

        def fetch(wallet):
            if wallet == FIRST_WALLET:
                started.set()
                if not release.wait(timeout=3):
                    raise AssertionError("Timed out waiting for the test to release the request")
                raise RuntimeError("Provider failed")
            return sample_report(wallet)

        def first_lookup():
            try:
                server.wallet_report(FIRST_WALLET)
            except Exception as error:
                errors.append(error)

        with (
            patch.object(server, "MAX_CONCURRENT_LOOKUPS", 1),
            patch.object(server, "_fetch_wallet_report", side_effect=fetch),
        ):
            worker = threading.Thread(target=first_lookup)
            worker.start()
            try:
                self.assertTrue(started.wait(timeout=3))
                with self.assertRaises(server.LookupLimitError):
                    server.wallet_report(FIRST_WALLET)
                with self.assertRaises(server.LookupLimitError):
                    server.wallet_report(SECOND_WALLET)
            finally:
                release.set()
                worker.join(timeout=3)

            self.assertFalse(worker.is_alive())
            self.assertEqual([str(error) for error in errors], ["Provider failed"])
            self.assertEqual(server.wallet_report(SECOND_WALLET), sample_report(SECOND_WALLET))

    def test_http_limit_preserves_health_check_and_returns_retry_after(self):
        with (
            patch.object(server, "API_KEY", "unit-test-placeholder"),
            patch.object(server, "MAX_LOOKUPS_PER_WINDOW", 1),
            patch.object(server, "_fetch_wallet_report", side_effect=sample_report) as fetch,
            server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as httpd,
        ):
            worker = threading.Thread(target=httpd.serve_forever)
            worker.start()
            try:
                base_url = f"http://127.0.0.1:{httpd.server_port}"
                with urlopen(f"{base_url}/api/wallet?address={FIRST_WALLET}", timeout=3) as response:
                    self.assertEqual(json.load(response), sample_report(FIRST_WALLET))

                with self.assertRaises(HTTPError) as error:
                    urlopen(f"{base_url}/api/wallet?address={SECOND_WALLET}", timeout=3)
                with error.exception as response:
                    self.assertEqual(response.code, 429)
                    self.assertGreater(int(response.headers["Retry-After"]), 0)
                    self.assertIn("Try again", json.load(response)["error"])

                with urlopen(f"{base_url}/healthz", timeout=3) as response:
                    self.assertEqual(json.load(response), {"ok": True})
                fetch.assert_called_once_with(FIRST_WALLET)
            finally:
                httpd.shutdown()
                worker.join(timeout=3)


class HeliusErrorsTest(unittest.TestCase):
    def test_error_omits_the_request_url_and_query_credentials(self):
        response = requests.Response()
        response.status_code = 401
        response.url = "https://example.invalid/?api-key=unit-test-placeholder"

        with patch.object(helius.requests, "get", return_value=response):
            with self.assertRaises(RuntimeError) as error:
                helius._get_page(response.url, {})
        self.assertEqual(str(error.exception), "Could not fetch transactions from Helius (HTTP 401).")
        self.assertTrue(error.exception.__suppress_context__)


if __name__ == "__main__":
    unittest.main()
