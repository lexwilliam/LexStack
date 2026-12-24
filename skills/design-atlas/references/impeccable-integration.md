# Integrating `$impeccable` Reviews into Design Atlas

`design-atlas` composes directly with the `$impeccable` skill so every documented page receives both **visual/heuristic design critique** and **technical UI audit** feedback inside the HTML atlas.

---

## 1. Which `$impeccable` Commands Map to Which Phase

| Design Atlas Phase | `$impeccable` Command | Purpose |
|---|---|---|
| Phase 2 (Design System) | `$impeccable document` | Generate or refresh `DESIGN.md` with YAML token frontmatter and the 8 canonical sections when a repo has no `DESIGN.md` or it has drifted. Never silently overwrite an existing `DESIGN.md`. |
| Phase 4 (Design Review) | `$impeccable critique` | Evaluate each screen like a design director: Design Specificity verdict, Nielsen's 10 Heuristics (`0–4` per applicable heuristic, total `/40` or `/applicableMax`), Cognitive Load, Emotional Journey, Strengths, P0–P3 Priority Issues, and Persona Red Flags. |
| Phase 4 (Technical Audit) | `$impeccable audit` (web) / `audit.native.md` (iOS, Android, RN, Flutter) | Score 5 measurable dimensions (`0–4` each, total `/20`): Accessibility, Performance, Theming/Appearance, Responsive Design / Platform Conformance, and Implementation Integrity / Adaptivity. |

---

## 2. Platform Routing Rules

- **Web & Desktop (CDP-capable):**
  - Run `$impeccable context` once per repo.
  - `$impeccable critique` uses **dual-agent** isolation (Assessment A: unanchored design review; Assessment B: deterministic `impeccable detect --json` + browser evidence) whenever sub-agents are available. If running single-context, record `method: "single-context-degraded"` honestly — never hide degradation.
  - `$impeccable audit` follows `audit.md` (Accessibility, Performance, Theming, Responsive Design, Implementation Integrity).
- **Native & Hybrid Mobile (`ios`, `android`, `react-native`, `flutter`, `adaptive`):**
  - Do **not** run `impeccable detect` on native source (it scans web markup only, so an empty output would falsely look clean).
  - `$impeccable critique` runs Assessment A directly against source + rendered device screenshots; record `method: "native-review"`.
  - `$impeccable audit` follows `audit.native.md` (VoiceOver/TalkBack Accessibility, Performance, Appearance & Theming, Platform Conformance, Adaptivity).

---

## 3. Scaling Strategy Across App Sizes

Running full dual-agent critiques on 150 screens sequentially can take hours and bloat context. Scale cleanly by app size:

| App Size | Strategy | `impeccable.method` Value |
|---|---|---|
| **Small (1–15 pages)** | Run full `$impeccable critique` + `$impeccable audit` on **every page**. | `dual-agent` or `native-review` |
| **Medium (16–50 pages)** | Run full `$impeccable critique` + `audit` on **all core/entry pages + 1 representative page per subflow + every page with QA failures or significant drift**. Run a compact rubric pass on remaining sibling screens (scoring heuristics + listing P0–P2 issues). | `dual-agent` / `native-review` for full passes; `rubric-pass` for siblings |
| **Large (50+ pages)** | Group screens by **archetype** (Auth, Dashboard/Home, List/Filter, Detail, Multi-Step Form, Sheet/Modal, Settings). Run full `$impeccable critique` + `audit` on **1–2 archetype exemplars per module + all failing/high-drift screens**. Propagate systemic module findings to sibling screens with targeted per-screen visual checks. | `dual-agent` / `native-review` for exemplars; `rubric-pass` for siblings |

---

## 4. Mapping `$impeccable` Output into `atlas-data.json`

For each reviewed screen node, populate `node.impeccable`:

```json
"impeccable": {
  "method": "native-review",
  "critiqueScore": 28,
  "critiqueMax": 40,
  "auditScore": 14,
  "auditMax": 20,
  "specificityVerdict": "Authored for fleet operations; dense status badges work well, though the empty-state card looks generic.",
  "heuristics": [
    { "name": "Visibility of System Status", "score": 3, "note": "Sync badge clear; upload progress lacks ETA" },
    { "name": "Consistency and Standards", "score": 2, "note": "Uses legacy modal header on iOS" }
  ],
  "auditDimensions": [
    { "name": "Accessibility", "score": 3, "note": "2 icon buttons missing accessibilityLabel" },
    { "name": "Appearance & Theming", "score": 2, "note": "3 hardcoded hex values leak in Dark Mode" }
  ],
  "strengths": [
    "Clear single-column scannability in field lighting",
    "Primary action stays anchored above the safe area"
  ],
  "issues": [
    {
      "severity": "P1",
      "title": "Icon-only filter button lacks accessible label and 44pt hit area",
      "why": "TalkBack/VoiceOver users hear 'Unlabeled button' and field drivers mis-tap it.",
      "fix": "Wrap in canonical IconButton (44pt/48dp) with localized 'Filter bookings' label.",
      "command": "$impeccable harden"
    }
  ],
  "personaRedFlags": [
    "Field Driver (one-handed): Bottom sheet primary CTA sits inside gesture inset on iOS."
  ]
}
```

### Allowed `$impeccable` Follow-Up Commands

Only recommend real `$impeccable` commands in `issues[].command`:
`$impeccable adapt`, `$impeccable animate`, `$impeccable audit`, `$impeccable bolder`, `$impeccable clarify`, `$impeccable colorize`, `$impeccable critique`, `$impeccable delight`, `$impeccable distill`, `$impeccable document`, `$impeccable harden`, `$impeccable layout`, `$impeccable onboard`, `$impeccable optimize`, `$impeccable overdrive`, `$impeccable polish`, `$impeccable quieter`, `$impeccable shape`, `$impeccable typeset`.
