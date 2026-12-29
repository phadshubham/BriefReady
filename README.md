# BriefReady • InnovateX

Local Round 2 prototype for freelancers reviewing a client message. Tested with Python 3.12 and Node 24 on Linux.

## Ollama first
Install [Ollama](https://ollama.com/download), start it locally and run `ollama pull qwen2.5:3b` once. Every review automatically tries this model on 127.0.0.1 port 11434. To choose another installed local model, set OLLAMA_MODEL before launch. No API key is needed.

Try “Build a website. Maybe include a blog?” and check the label above Scope review. An Ollama label means the model returned a validated classification. Rule-based fallback shows why the model was skipped after an unsuccessful attempt. If everything is ambiguous, that is valid and the app keeps the uncertainty.

## Run in Antigravity
Install Python 3.12 and Node.js 24. Open this folder and run `python start.py` (or `py -3.12 start.py` on Windows). The launcher creates a virtual environment, installs dependencies, builds the UI, runs the unit tests and starts http://127.0.0.1:8765/ locally. Internet access is needed for initial setup. Press Ctrl+C to stop.

Try **Try turf example** then **Review request**. Check that booking is confirmed while team formation remains open. Explore the hypothetical match and verify the draft stays unchanged. Edit a question and use **Copy questions only**. Keep the section headings intact for question extraction. Try “Include payments. No payments.” and check that neither instruction becomes a commitment.

Codex added the launcher, portable asset copy, question-only clipboard action and conflict tests. Linux verification covered 16 logic tests and Chromium at 375 and 1366 pixels. Windows execution remains unverified.

## Manual setup and tests
    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    npm ci
    npm run build
    bash check.sh
    python -m uvicorn app:app --host 127.0.0.1 --port 8765

Open http://127.0.0.1:8765/ and try the turf example. Review the original and evidence, edit the text including checklist markers, and copy. Refresh clears edits. check.sh uses port 8765 and Linux Chromium from @sparticuz/chromium. Run before starting the server. Run python -m unittest separately for logic only.

## Boundaries
- app.py serves the built React UI and POST /api/review accepting JSON {"text":"Build a website."} up to 4000 characters. See /docs for generated schema. No database, accounts, analytics or hosted inference.
- review.py owns Pydantic Review and Item. IDs derive from sentence text or fixed decision keys. Exact quote offsets are zero-based Python code points, end exclusive. Missing decisions have null spans. Dependencies list related item IDs. Human decision is reserved and remains null. Draft edits never change evidence.
- Sentence rules preserve client wording except a narrow grammar for vague website/app requests. Potential polarity conflicts within selected topics and multiple timing statements go to review. Ollama classifies all distinct sentences as confirmed or unclear. Validation requires complete verbatim evidence without duplicates. Local checks guard against vague or conflicting commitments and can isolate a concrete artifact in a mixed sentence. Deterministic rules supply missing decisions and questions. Missing service or model triggers immediate fallback. Timeout, invalid or empty output gets one retry, with a 20-second read timeout per attempt. Codex implemented this change and tested simulated model responses and the actual offline path. Live inference remains unverified.
- main.tsx renders text safely, sorts conflict, blocker and rework questions by priority and copies up to five with the edited brief. style.css controls responsive layout.

## Limitations and next steps
English heuristics can miss implied or compound requirements, ambiguous dates, contradictions and exclusions. Sentence splitting can break abbreviations. Questions may repeat known information. Review every output before sending. No general semantic entailment engine, linked decisions, general-purpose simulation or persistence yet. Next validate a constrained extractor against human-labelled diverse prompts, measure false confirmations, recall and question coverage, and collect consented usability feedback. Validate the turf comparison with real users before expanding it. Keep all options hypothetical until approved.

Proposed Round 3 work pending team agreement
1. Reconcile replies against the original evidence and display conflicts for approval.
2. Propagate approved decisions across linked screens, checklist and questions.
3. Compare saved scope versions with dependency changes and rollback.

## Contribution and submission log
Team supplied proposal, example, requirements and role plan. OpenAI Codex generated this initial code, tests and documentation, read the proposal and official problem via Drive and ran local checks. No prior project code, templates, datasets or paid services used. Reused dependencies are recorded in package-lock.json and requirements.txt including React, TypeScript, esbuild, FastAPI, Pydantic, HTTPX, Uvicorn and Playwright. Browser checks are automated, not participant feedback.

Planned ownership only. Record actual work and commit references here as it happens.
- Shubham Phad (lead) • backend, evidence, models and simulation logic
- Jeevesh Pandey • React UI, evidence, customization and previews
- Aayush Dalvi • dependencies, questions, draft, integration, testing and deployment

Use 1 January 2027 at 10 AM IST as safe cutoff. Selection email says lead submits once. Public information indicates January 2 and individual entries. Verify in organizer group before submitting. Confirm scope with team before final PDF. Prepare approved judge link and source link, check both signed out, document completed features, changes, actual contributions, testing, stack and three improvements. GitHub upload authorized by the lead. Public deployment and submission pending approval.

## Turf comparison
Codex added Scope.tsx, a fixed React comparison for partial-team football bookings. Try the turf example and select Open match, then Join last place. The sample changes from 9 to 10 players and lets you leave. Comparing whole turf, open matches and recruitment never edits the draft or records an approval. Other domains retain generic evidence review. Automated checks covered these interactions, unchanged draft text, copy, and switching back to generic review at 375 and 1366 pixels.
