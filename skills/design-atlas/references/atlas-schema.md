# Design Atlas Data Schema (`atlas-data.json`)

`scripts/build_atlas.py` consumes an `atlas-data.json` file with the schema below. It supports **1 to N platforms** (e.g., Web-only, Android + iOS, Web + Android + iOS + Desktop) and gracefully omits UI sections when optional blocks are empty.

---

## Top-Level Structure

```json
{
  "appName": "Acme Product — Cross-Platform Design Atlas",
  "subtitle": "Web, iOS & Android Design System, Visual QA, Component Consistency & $impeccable Review",
  "generatedAt": "2026-12-24T15:30:00+07:00",
  "defaultTheme": "light",
  "platforms": [
    {
      "id": "web",
      "label": "Web (Next.js)",
      "short": "WEB",
      "stack": "react-tailwind",
      "repo": "/abs/path/to/acme-web"
    },
    {
      "id": "android",
      "label": "Android (Compose)",
      "short": "AND",
      "stack": "android",
      "repo": "/abs/path/to/acme-android"
    },
    {
      "id": "ios",
      "label": "iOS (SwiftUI)",
      "short": "iOS",
      "stack": "ios",
      "repo": "/abs/path/to/acme-ios"
    }
  ],
  "designSystem": {
    "name": "Acme Design System",
    "version": "2.4.0",
    "sourceDocs": ["DESIGN.md", "packages/ui/COMPONENTS.md"],
    "summary": "Neutral slate surfaces with Cobalt primary accent, Manrope display + Inter body typography.",
    "tokens": {
      "colors": [
        { "name": "brand.primary", "role": "Primary action & focus", "light": "#2563EB", "dark": "#60A5FA" },
        { "name": "surface.canvas", "role": "App background", "light": "#F8FAFC", "dark": "#0B0E14" },
        { "name": "surface.card", "role": "Card & sheet container", "light": "#FFFFFF", "dark": "#151B24" },
        { "name": "text.primary", "role": "Primary ink", "light": "#0F172A", "dark": "#F8FAFC" },
        { "name": "status.danger", "role": "Destructive & error", "light": "#DC2626", "dark": "#F87171" }
      ],
      "typography": [
        { "name": "Display / H1", "family": "Manrope", "size": "28px / 34px", "weight": "700", "usage": "Screen titles & hero metrics" },
        { "name": "Body / Default", "family": "Inter", "size": "15px / 22px", "weight": "400", "usage": "Primary reading & form content" }
      ],
      "spacing": ["4px (xs)", "8px (sm)", "12px (md)", "16px (lg)", "24px (xl)", "32px (2xl)"],
      "radius": ["6px (sm)", "10px (md)", "14px (lg)", "999px (pill)"]
    },
    "components": [
      {
        "name": "PrimaryButton",
        "category": "Primitive",
        "status": "canonical",
        "platforms": {
          "web": "packages/ui/Button.tsx",
          "android": "core/designsystem/AcmeButton.kt",
          "ios": "DesignSystem/Primitives/AcmeButton.swift"
        },
        "adoptedPages": 18,
        "bypassedPages": ["checkout_payment"],
        "notes": "44pt/48dp min touch target, loading spinner, disabled state."
      }
    ]
  },
  "groups": [
    {
      "name": "Auth",
      "accent": "#3B5BDB",
      "subflows": [
        { "name": "Entry & Sign In", "ids": ["splash", "login"] },
        { "name": "Sign Up & Recovery", "ids": ["register", "forgot_password"] }
      ]
    }
  ],
  "nodes": [
    {
      "id": "login",
      "label": "Sign In",
      "group": "Auth",
      "subflow": "Entry & Sign In",
      "route": "/login",
      "status": "passed",
      "parity": "significant",
      "diffCategory": "Form Validation",
      "diffNotes": "Web shows inline field errors below each input; iOS shows a top toast banner.",
      "darkModeStatus": "passed",
      "darkModeNotes": "All three platforms pass AA contrast in Dark Mode.",
      "platforms": {
        "web": {
          "status": "passed",
          "lightImg": "./shots/web/light/login.png",
          "darkImg": "./shots/web/dark/login.png",
          "notes": "Keyboard focus ring visible; Enter submits form.",
          "sourceFiles": ["apps/web/src/pages/LoginPage.tsx"],
          "componentsUsed": ["PrimaryButton", "TextField"],
          "nonSharedComponents": ["LegacySocialButton"]
        },
        "android": {
          "status": "passed",
          "lightImg": "./shots/android/light/login.png",
          "darkImg": "./shots/android/dark/login.png",
          "notes": "Compose screen using AcmeTextField and AcmeButton.",
          "sourceFiles": ["feature/auth/LoginScreen.kt"],
          "componentsUsed": ["AcmeButton", "AcmeTextField"],
          "nonSharedComponents": []
        },
        "ios": {
          "status": "passed",
          "lightImg": "./shots/ios/light/login.png",
          "darkImg": "./shots/ios/dark/login.png",
          "notes": "SwiftUI view; uses raw Color(hex:) for forgot-password link.",
          "sourceFiles": ["Features/Auth/LoginView.swift"],
          "componentsUsed": ["AcmeButton"],
          "nonSharedComponents": ["TextFormField3"]
        }
      },
      "driftFindings": [
        {
          "severity": "P1",
          "platform": "ios",
          "rule": "bypassed-shared-component",
          "message": "Uses legacy TextFormField3 instead of canonical AcmeTextField.",
          "file": "Features/Auth/LoginView.swift",
          "line": 48,
          "expectedComponent": "AcmeTextField"
        },
        {
          "severity": "P2",
          "platform": "web",
          "rule": "raw-hex-color",
          "message": "Hardcoded #1D4ED8 instead of var(--color-brand-primary).",
          "file": "apps/web/src/pages/LoginPage.tsx",
          "line": 92,
          "expectedComponent": "var(--color-brand-primary)"
        }
      ],
      "impeccable": {
        "method": "dual-agent",
        "critiqueScore": 29,
        "critiqueMax": 40,
        "auditScore": 15,
        "auditMax": 20,
        "specificityVerdict": "Clean and focused, though the social-login divider feels generic.",
        "strengths": [
          "Clear primary hierarchy with zero competing CTAs",
          "Strong dark-mode surface contrast on Android and Web"
        ],
        "issues": [
          {
            "severity": "P1",
            "title": "Error feedback diverges across platforms",
            "why": "iOS toast disappears before users finish reading password rules.",
            "fix": "Render persistent inline validation beneath the password input on iOS to match Web and Android.",
            "command": "$impeccable clarify"
          }
        ],
        "personaRedFlags": [
          "First-Timer: Forgot Password link contrast drops below 4.5:1 on iOS light mode."
        ]
      }
    }
  ],
  "edges": [
    {
      "from": "login",
      "to": "register",
      "scenario": "Tap Create Account",
      "status": "passed",
      "platforms": ["web", "android", "ios"],
      "notes": ""
    }
  ]
}
```

---

## Field Notes & Defaults

- **Image paths (`lightImg`, `darkImg`):** May be relative to `atlas-data.json`, absolute file paths, or already-encoded `data:image/...` URIs. `scripts/build_atlas.py` resolves local paths and either embeds compressed JPEGs (default) or copies/links them (`--external-images`).
- **Backwards compatibility:** If a node uses legacy flat `androidImg` / `iosImg` / `androidDarkImg` / `iosDarkImg` / `androidNotes` / `iosNotes` fields, `build_atlas.py` automatically normalizes them into `platforms.android` and `platforms.ios`.
- **`status` values:** `passed` | `failed` | `warning` | `untested`.
- **`parity` values:**
  - `consistent` — aligned across all applicable platforms and pages.
  - `minor` — small platform-idiomatic differences (acceptable, worth noting).
  - `significant` — material layout, hierarchy, copy, state, or visual divergence that should be aligned.
  - `single_platform` — screen intentionally exists on only one platform.
  - `missing` — screen exists on some platforms and is unexpectedly missing on another.
- **`groups` auto-discovery:** If `groups` is omitted or incomplete, `build_atlas.py` automatically derives groups from `nodes[].group` and subflows from `nodes[].subflow` with distinct accessible accent colors.
- **Mind-map layout:** Node `(x, y)` positions are computed automatically from `groups`, `subflows`, and directed `edges` DAG depth — never hand-author pixel coordinates.
