# CodeSmiths Phase 2 design review

Open [the interactive prototype](prototypes/index.html) locally in a browser. Use the Direction selector to compare **Evidence Ledger** (recommended, pending approval), **Knowledge Atlas**, and **Operations Journal**. The prototype is self-contained and labeled synthetic. No button invokes a production API, uploads a file, creates an account, or changes permissions.

Try the workspace switcher and Create workspace flow; ask the sample outage question and open its illustrative source passage; review Documents and simulate an upload step; select graph entities by pointer or keyboard; inspect unavailable integrations and settings. The activity screen deliberately has no fabricated live entries.

Representative captures: [Ledger desktop](screenshots/ledger-desktop-overview.png), [Atlas desktop](screenshots/atlas-desktop-overview.png), [Journal desktop](screenshots/journal-desktop-overview.png), [Ledger 390 px](screenshots/ledger-mobile-overview.png), and [Ledger 320 px](screenshots/ledger-small-overview.png). The `screenshots/` directory contains 90 captures: three directions × five viewports × six screens.

`prototype-interactions.json` records a mobile touch walkthrough of example sign-in, workspace creation, question, evidence dialog, and upload disclaimer. `prototype-check.json` records Playwright render checks at 1440, 1280, 768, 390 and 320 px. It verifies route headings, horizontal overflow and mobile menu/navigation. `existing-app-check.json` records a fresh Playwright check of the existing production frontend: its 390 px main column remains 134 px wide. This is the reference for Phase 2 design decisions, not a new technical audit.

The eight requested design documents are in this directory. [Design directions](DESIGN_DIRECTIONS.md) explains the alternatives and recommendation; [decisions and tradeoffs](DECISIONS_AND_TRADEOFFS.md) records approval choices. Phase 3 remains gated on explicit selection and backend contracts.

