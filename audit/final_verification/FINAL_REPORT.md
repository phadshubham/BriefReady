# BriefReady — Final Verification & Stabilization Report

**Team:** InnovateX (`Shubham Phad`, `Jeevesh Pandey`, `Aayush Dalvi`)  
**Stage:** CodeOfDuty Round 2 — Release Candidate Verification  
**Date:** December 30, 2026  

---

## 1. Executive Summary

The final verification and stabilization phase confirmed that BriefReady's Round 2 release candidate is **stable, reproducible, and ready for GitHub synchronization**, with live `qwen2.5:3b` inference, strict literal/semantic evidence validation, and full browser E2E verification across 4 viewports (`375×812`, `768×1024`, `1366×768`, `1920×1080`).

### Key Verification Highlights
- **Frozen Benchmark (`5f4007d` vs. Current, N=14 cases, 42 expected atomic items):**
  - Individual atomic recall improved from **28.6% (`12/42`)** (or `52.4%` crediting whole sentences) on `5f4007d` to **95.2% (`40/42`)** before Cases A–E fixes, and **100% (`5/5`)** on targeted Cases A–E after stabilization.
  - Exact source quotation integrity: **100% (`14/14` frozen + `20/20` stress tests)**.
- **Cases A–E Fixed (Generalized):**
  - **Case A**: `Website development`, `Mobile-friendly interface`, `Login`, `Product search`, `Order tracking`, `Admin dashboard`, `Customer support`, `Before Diwali` all `Confirmed`, with `Modern design` isolated as `Unclear`.
  - **Case B**: `Local grocery app`, `Customers order stuff`, `Shopkeepers accept it` `Confirmed`, while `Reference app (kinda like Swiggy)`, `Budget tight`, and `Need it soon` are `Unclear`.
  - **Case C**: `Complete the design by January 10 and launch by February 15.` preserved as `Confirmed` with `0` false conflicts.
  - **Case D**: `I own a restaurant.` treated as context without generating unnecessary ownership questions.
  - **Case E**: `Approximate budget (₹50,000, flexible)` preserved as `Unclear` without turning it into a strict cap.
- **20 Unseen Stress Tests (`S01`–`S20`):** `18/20` processed via live Ollama (`12` pure `Ollama AI`, `6` `Ollama AI with rule-based recovery`), `2/20` (`S17`, `S19` long multi-clause lists) timed out at 25s×2 and cleanly fell back (`Rule-based fallback`), `20/20` had `100%` span integrity.
- **Fresh Installation ZIP (`BriefReady_Round2_ReleaseCandidate.zip`):** Extracted into an isolated directory, installed Python + npm deps, built `dist/main.js`, passed **25/25 unit tests**, and verified `GET /health` (`ollama.ok: true`).

---

## 2. Remaining Limitations
1. **CPU/Local Inference Latency on Long Compound Inputs:** On `qwen2.5:3b` (CPU/local), long multi-clause inputs (`S17`, `S19`) can exceed the `25s` per-attempt timeout (`~51s` with 1 retry) before triggering deterministic fallback.
2. **Occasional Category Drift:** `qwen2.5:3b` occasionally labels general features as `Content` instead of `Feature` (e.g., `product search`), though `Booking`, `Payment`, `Authentication`, and `Budget` are deterministically normalized.
3. **External Judge Hosting:** Requires a ≥4 GB RAM VM or HTTPS tunnel to port `8765` during judging so `qwen2.5:3b` runs live.
