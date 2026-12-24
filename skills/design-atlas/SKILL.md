---
name: design-atlas
description: "Document an application's design system, audit every page/screen for UI QA, shared-component drift, and cross-page/cross-platform consistency, run $impeccable reviews per page, and generate a self-contained interactive HTML mind-map + screenshot atlas. Works across single-repo and multi-repo projects on Web, iOS, Android, React Native, Flutter, Desktop, and Hybrid stacks."
metadata:
  version: 1.0.0
  author: lexwilliam
  repository: lexwilliam/LexStack
---

# Design Atlas

Build a complete, living visual and technical map of a product's UI across one or more repositories and platforms:

1. **Design System Documentation** — tokens, primitives, composites, patterns, and `DESIGN.md` (via `$impeccable document` when missing or stale).
2. **Shared-Component & Consistency Audit** — detect bypassed shared components, hardcoded tokens, intra-platform page inconsistencies, and cross-platform UI/placement drift.
3. **Full-Page Visual QA & Flow Mapping** — capture every page/screen (Light + Dark mode where applicable), map navigation flows, and record per-page QA outcomes.
4. **`$impeccable` Review Per Page** — attach `$impeccable critique` (Nielsen heuristics, design specificity, cognitive load, persona red flags) and `$impeccable audit` (web or native technical quality) scores and P0–P3 findings to every reviewed page.
5. **Interactive HTML Mind-Map & Screenshot Atlas** — generate a self-contained interactive HTML report with a pan/zoom flow mind-map, filterable screenshot gallery, Design System & Drift dashboard, `$impeccable` Reviews view, side-by-side inspector, and fullscreen lightbox.

Resolve `<skill-dir>` as the directory containing this `SKILL.md`. Bundled scripts live in `<skill-dir>/scripts/` and reference docs in `<skill-dir>/references/`.

---

## When to Use

- Auditing and documenting all pages/screens of a web app, mobile app, desktop app, or multi-repo suite (e.g., Web + iOS + Android).
- Checking whether pages actually use shared design-system components vs. hand-rolled or legacy duplicates.
- Comparing cross-platform UI parity (e.g., Android vs. iOS, Mobile vs. Web) and Light vs. Dark mode fidelity.
- Combining full-app visual QA with `$impeccable` design critiques and technical audits into one shareable HTML atlas.

---

## Workflow

Execute the five phases below in order. Skip a sub-step only when the user explicitly narrows scope (for example, "static drift audit only, skip screenshots") — and mark skipped fields honestly in the output rather than fabricating data.

### Phase 1: Workspace & Multi-Repo Discovery

1. **Identify all target repos and platforms.**
   - Inspect the current workspace and any sibling/linked repos the user names (multi-repo workspaces commonly pair `*-web`, `*-ios`, `*-android`, `*-mobile`, `*-desktop`, and `*-design-system`).
   - Record each platform with a stable `id` (e.g., `web`, `android`, `ios`, `rn`, `flutter`, `desktop`), human `label`, short badge (`WEB`, `AND`, `iOS`, `RN`, `FLT`), repo path, and UI framework.
2. **Locate design system sources.**
   - Search each repo for `DESIGN.md`, `PRODUCT.md`, `COMPONENTS.md`, `PATTERNS.md`, token JSON/CSS/Tailwind/theme files, and shared UI modules (`packages/ui`, `components/ui`, `:core:designsystem`, `DesignSystem/`, `lib/design_system/`, etc.).
3. **Enumerate every page/screen and navigation edge.**
   - Walk routers, navigation graphs, tab bars, sheets, modals, and auth/guarded flows across all repos (`app/` or `pages/` or `routes/`, SwiftUI `NavigationStack`/`sheet`/`TabView`, Compose `NavHost`/Android Activities & Fragments, Expo Router/React Navigation, Flutter `GoRouter`/`Navigator`).
   - Group pages into logical **Modules** (e.g., `Auth`, `Home`, `Bookings`, `Settings`) and **Subflows** (e.g., `Sign In`, `Checkout Wizard`, `Account & Billing`).
   - Align equivalent pages across platforms under one canonical screen `id` (e.g., `checkout_payment`) so cross-platform screenshots and parity diffs pair automatically. Mark platform-exclusive screens explicitly (`parity: "single_platform"`).

---

### Phase 2: Design System Documentation & Component Consistency Audit

Read [references/drift-checklist.md](references/drift-checklist.md) before auditing.

1. **Document or refresh the design system.**
   - If `DESIGN.md` is missing (or stale and the user approves updating it), follow `$impeccable document` to extract tokens (colors Light/Dark, typography, spacing, radius) and canonical components. Never silently overwrite an existing `DESIGN.md`.
   - Build the canonical **Shared Component Inventory**: every blessed primitive and composite (Button, TextField, Card, Sheet/Dialog, Badge/Pill, Tabs, ListRow, Empty/Error/Loading states, Navigation chrome), plus known deprecated/legacy counterparts.
2. **Run the automated component & token drift scanner.**
   ```bash
   python3 <skill-dir>/scripts/audit_drift.py \
     --repo web:/abs/path/to/web \
     --repo android:/abs/path/to/android \
     --repo ios:/abs/path/to/ios \
     --json ./design-atlas/drift-report.json
   ```
   - Pass `--config <drift-rules.json>` to add project-specific banned legacy components (e.g., `TextFormField3`, `OldModal`) and canonical shared component expectations, or `--changed` for CI ratchet mode.
3. **Verify semantic & structural consistency manually across pages and platforms.**
   - Automated regex catches raw hex, off-system fonts, and raw primitives; follow up by inspecting page code and screenshots for:
     - **Bypassed shared components:** Hand-rolled buttons, cards, sheets, loaders, tabs, or status pills where a canonical shared component exists.
     - **Intra-platform page inconsistency:** Two pages in the same app solving the same UI pattern differently (e.g., inconsistent header heights, card radii, spacing rhythm, error states, or form validation placement).
     - **Cross-platform parity drift:** Significant layout, hierarchy, copy, action placement, or dark-mode divergence between equivalent screens across platforms (classify `parity`: `consistent`, `minor`, `significant`, `single_platform`, or `missing`).
   - Every finding must cite concrete evidence (`platform`, `file`, `line`, `rule`, `expectedComponent`, `severity`).

---

### Phase 3: Full-Page Screenshot Capture & Per-Page QA

Capture real rendered screenshots — never fabricate or reuse stale captures without noting it.

1. **Capture screenshots per platform** into `./design-atlas/shots/<platform>/<theme>/<screen-id>.png`:
   - **Web / Hybrid Web:** Use the harness's browser preview tools (`preview_*` / Playwright / `$impeccable shot`), capturing primary viewport (desktop `1440x900` and/or mobile `390x844`) in Light and Dark mode if the app supports themes.
   - **iOS / Android / React Native / Flutter:** Use the harness's device tools (`device_open` + `agent-device` / `device_screenshot` in T3 Code, or native simulator/emulator capture) in Light and Dark appearance.
   - **Desktop (Electron / WebView2):** Capture via CDP `Page.captureScreenshot` with the window visible on screen.
2. **Exercise flows and record QA outcomes.**
   - Walk each navigation edge (`from -> to`, `scenario`) and record whether the transition and screen `status` is `passed`, `failed`, `warning`, or `untested`.
   - Record concise, factual `notes` per platform (observed content, interactive states verified, validation/error behavior, dark-mode contrast or surface locks).
   - Compare paired screenshots side-by-side across platforms and fill in `parity`, `diffCategory`, and `diffNotes`.

---

### Phase 4: `$impeccable` Review Per Page & Module

Read [references/impeccable-integration.md](references/impeccable-integration.md) for the exact review and scaling protocol.

1. **Run `$impeccable` setup once per target repo** (`<impeccable-dir>/scripts/impeccable context`). If the launcher is unavailable, read `PRODUCT.md` and `DESIGN.md` directly and note it transparently.
2. **Evaluate screens with `$impeccable critique` and `$impeccable audit`:**
   - **Small apps (1–15 pages):** Run both `$impeccable critique` (Nielsen 10 heuristics out of `/40` or applicable max, design specificity verdict, cognitive load, persona red flags) and `$impeccable audit` (web `audit.md` or native `audit.native.md` out of `/20`) on every page.
   - **Medium apps (16–50 pages):** Run full `$impeccable critique` + `audit` on every primary entry/core flow page and at least 1 representative per subflow; run focused visual + rubric reviews on remaining sibling screens.
   - **Large apps (50+ pages):** Group by module/archetype, run full `$impeccable critique` + `audit` on representative archetype screens plus every screen flagged with failures or `significant` drift, and attach lightweight rubric scores + inherited systemic findings to the rest.
3. **Never hide degradation.** Record `impeccable.method` accurately (`dual-agent`, `native-review`, `single-context-degraded`, or `rubric-pass`).
4. **Attach actionable fixes.** Every P0–P3 issue attached to a page must include `severity`, `title`, `why`, `fix`, and a valid `command` (e.g., `$impeccable layout`, `$impeccable clarify`, `$impeccable polish`, `$impeccable harden`, `$impeccable adapt`).

---

### Phase 5: Build & Verify the Interactive HTML Atlas

Read [references/atlas-schema.md](references/atlas-schema.md) for the full `atlas-data.json` contract.

1. **Assemble `atlas-data.json`** combining:
   - Project & repo metadata + platform registry
   - Design System tokens, canonical component catalog, and adoption stats
   - Module/subflow hierarchy, page nodes (screenshots, QA notes, parity diffs, component drift findings, `$impeccable` reviews), and navigation edges
2. **Generate the interactive HTML report:**
   ```bash
   # Single-file portable HTML (compresses screenshots as embedded JPEG data URIs)
   python3 <skill-dir>/scripts/build_atlas.py \
     --input ./design-atlas/atlas-data.json \
     --output ./design-atlas/design-atlas.html

   # For very large suites (200+ screenshots), keep images external next to the HTML:
   python3 <skill-dir>/scripts/build_atlas.py \
     --input ./design-atlas/atlas-data.json \
     --output ./design-atlas/design-atlas.html \
     --external-images
   ```
   - Optional: pass `--drift-json ./design-atlas/drift-report.json` to merge raw scanner output into `atlas-data.json` automatically before rendering.
3. **Enforce Operate-mode UI craft (no AI-slop reports).**
   - Prefer `scripts/build_atlas.py` directly rather than hand-rolling ad-hoc HTML.
   - If you customize or extend the HTML template, follow `$impeccable` Operate-mode standards:
     - **Restrained studio palette:** Neutral paper/graphite (Light) or carbon/ash (Dark) surfaces with a single interactive accent; reserve semantic color strictly for real pass/fail/warn states — never rainbow pill strips or loud pastel boxes.
     - **No AI template clichés:** No fake gradient logo squares, no 4-card hero-metric KPI grids (use compact hairline summary strips with `tabular-nums`), no one-sided thick colored card borders (`border-top: 4px solid ...`), no eyebrow kickers above headings, and no Unicode/emoji icons (`⚠`, `◆`, `★`, `▶`) standing in for a drawn 1.5px-stroke SVG icon set.
     - **Studio chrome & density:** Compact single-row navigation bar + quiet contextual filter/telemetry sub-bar, consistent 1px borders, tight radii (`5–10px`), keyboard shortcuts (`/`, `Esc`, `1–4`, `0`), and themed browser surfaces (`::selection`, `caret-color`, `:focus-visible`, scrollbars).
4. **Verify mechanically and visually.**
   - Run `$impeccable`'s detector (`impeccable detect --json ./design-atlas/design-atlas.html`) when available to verify zero mechanical UI smells.
   - Open `design-atlas.html` in a browser or HTML preview tool and visually inspect Flow Map, Screens, Design System, Reviews, Light/Dark switching, and the Inspector drawer with zero console errors or clipping.
5. **Deliver the results.**
   - Report executive totals (pages mapped, platforms covered, QA pass/fail, significant parity diffs, component drift counts, `$impeccable` health scores & P0/P1 priorities).
   - Provide clickable links to `design-atlas.html`, `atlas-data.json`, and any updated `DESIGN.md`.
   - Recommend the top prioritized next actions (combining shared-component migrations and `$impeccable` commands).

---

## Bundled Files

- [references/atlas-schema.md](references/atlas-schema.md) — Complete JSON schema for `atlas-data.json` (N-platform, design system, drift, `$impeccable` reviews, mind-map edges).
- [references/drift-checklist.md](references/drift-checklist.md) — Multi-stack checklist for shared-component bypasses, token drift, intra-app inconsistency, and cross-platform parity.
- [references/impeccable-integration.md](references/impeccable-integration.md) — Playbook for running `$impeccable document`, `critique`, and `audit` (web & native) at scale inside Design Atlas.
- [scripts/audit_drift.py](scripts/audit_drift.py) — Zero-dependency multi-repo component & token drift scanner (JSON + CI `--changed` ratchet mode).
- [scripts/build_atlas.py](scripts/build_atlas.py) — Zero-dependency generator that builds the self-contained interactive HTML Mind-Map + Screenshot + Design System + `$impeccable` Atlas.
