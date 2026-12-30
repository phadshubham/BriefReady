"""Extended unit & API tests for BriefReady v2 atomic extraction, validation, conflicts, and health."""
import json
import unittest
from unittest.mock import patch
import httpx
from app import Request, health
from core.evidence_validator import validate_and_build_items
from review import review


class ExtendedTests(unittest.TestCase):
    def setUp(self):
        offline = patch("httpx.Client.post", side_effect=httpx.ConnectError("offline"))
        offline.start()
        self.addCleanup(offline.stop)

    def test_compound_atomic_split(self):
        text = "I need a modern mobile-friendly website with login, product search, order tracking, admin dashboard and customer support before Diwali."
        r = review(text)
        confirmed_claims = " ".join(i.claim.lower() for i in r.items if i.status == "Confirmed")
        for expected in ("login", "product search", "order tracking", "admin dashboard", "customer support", "diwali"):
            self.assertIn(expected, confirmed_claims)
        self.assertTrue(any(i.status == "Unclear" and "modern" in i.claim.lower() for i in r.items))

    def test_budget_confirmed_vs_flexible(self):
        r1 = review("My budget is ₹50,000.")
        self.assertTrue(any(i.category == "Budget" and i.status == "Confirmed" for i in r1.items))
        r2 = review("My budget is around ₹50,000 but flexible.")
        self.assertTrue(any(i.category == "Budget" and i.status == "Unclear" for i in r2.items))

    def test_budget_conflict(self):
        r = review("The maximum budget is ₹20,000. The maximum budget is ₹50,000.")
        budgets = [i for i in r.items if i.category == "Budget"]
        self.assertEqual(len(budgets), 2)
        self.assertTrue(all(i.status == "Unclear" and i.priority == 0 for i in budgets))
        self.assertEqual(r.summary.conflicts, 1)

    def test_compatible_dates_not_conflict(self):
        r = review("Complete design by January 10 and launch by February 15.")
        self.assertEqual(r.summary.conflicts, 0)

    def test_explicit_exclusions_confirmed(self):
        r = review("Build an e-commerce website with product listings and cash on delivery only. Do not include online payments.")
        self.assertTrue(any(i.polarity == "excluded" and i.status == "Confirmed" and "payment" in (i.quote or "").lower() for i in r.items))

    def test_semantic_payment_guard(self):
        text = "Customers can book slots online."
        raw = json.dumps({
            "requirements": [
                {"claim": "Online payments required", "category": "Payment", "status": "Confirmed", "polarity": "included", "quote": "book slots online"},
                {"claim": "Book slots online", "category": "Booking", "status": "Confirmed", "polarity": "included", "quote": "book slots online"},
            ]
        })
        items, rejected, _ = validate_and_build_items(raw, text)
        self.assertEqual(rejected, 1)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].category, "Booking")

    def test_partial_ollama_recovery_mode_label(self):
        text = "I want people to book games online. Keep it simple."
        raw = json.dumps({
            "requirements": [
                {"claim": "Book games online", "category": "Booking", "status": "Confirmed", "polarity": "included", "quote": "book games online"},
            ]
        })
        resp = httpx.Response(200, request=httpx.Request("POST", "http://localhost"), json={"message": {"content": raw}})
        with patch("httpx.Client.post", return_value=resp):
            r = review(text)
        self.assertTrue(r.mode.startswith("Ollama AI with rule-based recovery"))
        self.assertTrue(any("simple" in (i.quote or "").lower() and i.status == "Unclear" for i in r.items))

    def test_unicode_emoji_offsets(self):
        text = "⚽ Need turf booking for ₹5,000 before May 10."
        r = review(text)
        for i in r.items:
            if i.quote:
                self.assertEqual(text[i.start : i.end], i.quote)

    def test_api_health_and_validation(self):
        with patch("app.check_ollama_health", return_value={"ok": False, "reachable": False, "model": "qwen2.5:3b", "model_available": False, "detail": "Ollama unavailable"}):
            h = health()
            self.assertEqual(h["status"], "ok")
            self.assertFalse(h["ollama"]["ok"])
        with self.assertRaises(Exception):
            Request(text="...!!??")
