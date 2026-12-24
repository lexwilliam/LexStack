# Multi-Stack Component & Consistency Audit Checklist

Use this checklist in **Phase 2** alongside `scripts/audit_drift.py` to catch every class of UI inconsistency across single-repo and multi-repo projects.

---

## 1. Four Layers of Consistency to Check

| Layer | Question to Answer | Examples of Drift |
|---|---|---|
| **A. Token Compliance** | Are colors, typography, spacing, radii, and shadows coming exclusively from semantic design tokens? | Raw `#3B82F6` in a feature screen, `Color.Black`, `fontSize: 10`, ad-hoc `box-shadow`, dark-mode color hardcoded to light value |
| **B. Shared Component Adoption** | Does each page use canonical design-system components instead of hand-rolled or duplicated widgets? | Raw `<button className="bg-blue-600 ...">` instead of `<Button>`, `TextFormField3`/`SaveButton2`, copy-pasted modal/sheet shells, duplicate loading spinners |
| **C. Intra-Platform Page Consistency** | Do different pages within the same platform follow the same layout grammar and interaction patterns? | Page A has 16px screen padding and sticky bottom CTA; Page B has 24px padding and inline CTA; inconsistent empty states, badge shapes, or back-navigation placement |
| **D. Cross-Platform Parity** | Do equivalent screens across Web / iOS / Android / Hybrid preserve product truth while respecting native platform conventions? | Missing filter sheet on iOS, divergent field validation (toast vs. inline), swapped primary/secondary button hierarchy, dark mode broken on one platform |

> **Important nuance on Cross-Platform Parity:** Parity does **not** mean forcing iOS to look like Android or turning mobile into a shrunken website. Platform-idiomatic chrome (e.g., iOS back swipe + Cupertino sheets vs. Android Material top bar + predictive back vs. Web sidebar/hover states) is `consistent` or `minor`. Flag `significant` parity drift when information architecture, user affordances, states, branding, hierarchy, or data completeness diverge unintentionally.

---

## 2. Stack-Specific Signals

### Web (React, Next.js, Vue, Svelte, Astro, Angular, HTML/CSS)
- **Raw colors & tokens:** Hex literals (`#RRGGBB`), `rgb()`/`hsl()`/`oklch()` outside theme/token files; Tailwind arbitrary values (`bg-[#...]`, `text-[13px]`, `rounded-[11px]`) bypassing scale tokens.
- **Bypassed shared components:** Raw `<button>`, `<input>`, `<select>`, `<dialog>`, or custom `<div>` click handlers when the project has a shared component library (`components/ui/*`, `@org/ui`, shadcn/Radix wrappers).
- **Theming & dark mode:** Missing `dark:` or CSS-variable semantic mappings; hardcoded `bg-white` / `text-black` that break dark theme.
- **Typography & legibility:** Off-system `font-family` declarations or sub-`11px` body/label sizes (`text-[9px]`, `font-size: 10px`).

### Android (Jetpack Compose & XML)
- **Raw colors & tokens:** `Color(0xFF...)`, `Color.Black`/`Color.White`, `#RRGGBB` in XML, `@android:color/black|white` outside `:core:designsystem` or theme packages.
- **Bypassed shared components:** Direct `androidx.compose.material3.Button`/`OutlinedTextField`/`ModalBottomSheet` in `:feature:*` modules when canonical wrappers (e.g., `AppButton`, `AppTextField`, `AppSheetScaffold`) exist; legacy XML `Theme.MaterialComponents` or copy-pasted `include` overlays.
- **Typography & scaling:** `dp` used for text instead of `sp`, sub-`11sp` sizes, legacy font resources outside the canonical family.
- **Legacy libraries / drift:** Mixed image loaders (`Picasso`/`Glide` alongside `Coil`), mixed M2 + M3 themes.

### iOS (SwiftUI & UIKit)
- **Raw colors & tokens:** `Color(red:green:blue:)`, `Color(hex:)`, `UIColor(red:)`, `Color.black`/`Color.white`, legacy `"Color-*"` asset strings outside `DesignSystem/`.
- **Bypassed shared components:** Numbered legacy components (`*2`, `*3`, `*4`), custom text wrappers (`CustomText`, `SmallBoldText`), hand-rolled modal overlays instead of canonical DS components.
- **Typography & scaling:** Fixed `Font.system(size: ...)` defeating Dynamic Type, sub-`11pt` text sizes, legacy custom font names.
- **Layout anti-patterns:** `UIScreen.main.bounds` layout math, global `UIAppearance` side-effect mutations inside feature views.

### Hybrid & Cross-Platform (React Native / Expo, Flutter, KMP / Compose Multiplatform)
- **React Native / Expo:** Inline hex strings in `StyleSheet.create`, raw `TouchableOpacity`/`TextInput` bypassing shared primitives, platform-specific hacks without shared tokens, hardcoded `Dimensions.get('window')` widths instead of responsive layout.
- **Flutter:** Raw `Color(0xFF...)`, `Colors.black`/`Colors.white`, `TextStyle(fontSize: ...)` ignoring `Theme.of(context).textTheme` / `ColorScheme` / `ThemeExtension`, raw `ElevatedButton`/`TextField` bypassing shared DS widgets.

---

## 3. Severity Rubric for Drift Findings

- **P0 (Blocking):** Broken contrast/unreadable UI (e.g., dark text on dark surface), broken touch target or clipped primary action, missing critical flow on a platform.
- **P1 (Major):** Feature screen bypasses a canonical shared component with broken states/a11y, raw hardcoded colors breaking Dark Mode, or significant cross-platform functional/IA divergence.
- **P2 (Minor):** Isolated token bypass (hardcoded hex/spacing that happens to match today's light theme), minor spacing/radius mismatch between sibling pages, or unmigrated legacy wrapper.
- **P3 (Polish):** Subtle copy casing, icon weight variance, or low-impact micro-alignment differences.
