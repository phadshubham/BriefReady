# Round 3 Roadmap

BriefReady's Round 2 architecture (`Item.decision`, `dependencies`, `origin`, and immutable `original` text) lays the foundation for the three Round 3 commitments:

1. **Intelligent Client Reply Reconciliation**
   - Paste client email/WhatsApp replies; match answers to `Missing` and `Unclear` items, detect new contradictions against original evidence, and propose human-approved updates.
2. **Linked Multi-Screen Requirement Editing**
   - Editing or deciding a requirement automatically updates dependent clarification questions, scope previews, deliverables, and brief sections across views.
3. **Versioned Scope Comparison & Rollback**
   - Optional local SQLite persistence to save scope snapshots, diff added/removed requirements and dependency impacts, and restore earlier versions.
