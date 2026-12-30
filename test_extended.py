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
        bad = {"text": "...!!??"}
        with self.assertRaises(Exception):
            Request(**bad)

    def test_shared_quote_atomic_recovery(self):
        text = "I want an online store with cart and product categories."
        raw = json.dumps({
            "requirements": [
                {"claim": "Online store", "category": "Platform", "status": "Confirmed", "polarity": "included", "quote": text},
            ]
        })
        resp = httpx.Response(200, request=httpx.Request("POST", "http://localhost"), json={"message": {"content": raw}})
        with patch("httpx.Client.post", return_value=resp):
            r = review(text)
        claims = " | ".join(i.claim.lower() for i in r.items if i.status == "Confirmed")
        self.assertIn("online store", claims)
        self.assertIn("cart", claims)
        self.assertIn("product categories", claims)

    def test_semantic_validation_order(self):
        r1 = review("We might build a modern website later.")
        self.assertFalse(any(i.status == "Confirmed" for i in r1.items))

        r2 = review("We do not want a modern website.")
        self.assertFalse(any(i.polarity == "included" and i.status == "Confirmed" for i in r2.items))
        self.assertTrue(any(i.polarity == "excluded" for i in r2.items))

        r3 = review("We need a modern website.")
        self.assertTrue(any(i.status == "Confirmed" and "website" in i.claim.lower() for i in r3.items))
        self.assertTrue(any(i.status == "Unclear" and "modern" in i.claim.lower() for i in r3.items))

        r4 = review("We need a website but no online payments.")
        self.assertTrue(any(i.status == "Confirmed" and i.polarity == "included" and "website" in i.claim.lower() for i in r4.items))
        self.assertTrue(any(i.status == "Confirmed" and i.polarity == "excluded" and "payment" in i.claim.lower() for i in r4.items))

        r5 = review("We might add payments later, but product search is required.")
        self.assertTrue(any(i.status == "Unclear" and "payment" in i.claim.lower() for i in r5.items))
        self.assertTrue(any(i.status == "Confirmed" and "product search" in i.claim.lower() for i in r5.items))

    def test_no_duplicate_launch_date_questions(self):
        r = review("I run a football turf. I want people to book games online, even if they don’t have a full team. Keep it simple. We need it before the league starts.")
        qs = [i.question.lower() for i in r.items if i.question]
        date_qs = [q for q in qs if "date" in q or "league start" in q]
        self.assertEqual(len(date_qs), 1, qs)
