---
name: unboring
description: "Break out of safe, generic AI-generated UI templates and invent unforgettable, tactile, physical-world signature moments, interactive toys, and playful micro-physics (like thermal receipt printers that rip if yanked, foil boarding passes snipped by animated scissors, wax seals, developing Polaroids, or split-flap boards). Works across React Native/Expo, Web, iOS SwiftUI, Android Compose, and Flutter."
metadata:
  version: 1.0.0
  author: lexwilliam
  repository: lexwilliam/LexStack
---

# Unboring

Smash first-prompt AI UI sameness. Turn forgettable cards, confirmations, receipts, passes, onboarding steps, empty states, and share moments into **tactile, physical, playable signature moments** that make users smile, play with the interface, screen-record it, and come back.

Resolve `<skill-dir>` as the directory containing this `SKILL.md`. Deep playbooks live in `<skill-dir>/references/`.

---

## Core Mandate: Refuse Prompt #1

Every basic AI solves a UI request the same sterile way: a rounded rectangle, a centered icon in a pastel circle, a bold title, muted body copy, a generic pill badge, and maybe an off-the-shelf confetti explosion.

When `$unboring` is active:
1. **Explicitly name the First-Prompt Cliché** for the current feature and **ban it**.
2. **Permission to bend safe guidelines on the hero artifact:** Standard design-system rules optimize for predictability. Here, you have explicit permission to break out of flat-card orthodoxy on the **1–2 emotional focal moments per flow** — while keeping surrounding navigation, legibility, and primary actions rock-solid so the showpiece pops against calm space.
3. **Never substitute cheap decoration for real interaction:** Adding a glowing gradient border, floating blobs, or a stock Lottie animation is NOT `$unboring` — that is *more* AI slop. Real memorability comes from **domain-authentic physical metaphors, crisp multi-layer geometry, UI-thread physics, haptic rhythm, and playable curiosity rewards**.

---

## Workflow

### Phase 1: Diagnose the Emotional Beat & Ban the Cliché

Before pitching or coding, answer these four questions briefly in your head (or in 4 tight bullets):
1. **What real message/data is being delivered?** (e.g., split bill total, completed trip summary, unlocked streak, invite link, payment receipt, empty state, onboarding payoff)
2. **What should the user *feel* right here?** (relief, pride, anticipation, mischievous delight, ownership, closure)
3. **What is the First-Prompt AI Cliché we refuse to build?** (name it explicitly so you don't slide back into it)
4. **Where is the surrounding calm?** Identify what stays clean and functional so the hero artifact owns the stage.

---

### Phase 2: The 3-Concept Divergence Pitch

Unless the user explicitly says **"just build it"** / **"skip pitch"** / names the exact metaphor they already want, ALWAYS pitch **3 structurally different concepts** before writing code. Never pitch 3 color/layout variations of the same card.

Read [references/metaphor-library.md](references/metaphor-library.md) when you need fresh physical-world inspiration outside your defaults.

Each pitch must come from a distinct creative lane:

1. **Concept A — Tactile Physical Artifact**
   - Translates the screen's information into a real-world object people love holding, stamping, folding, printing, or collecting (e.g., a 3-layer brushed-metal thermal printer feeding a receipt; a die-cut perforated boarding pass with gyroscope foil shine and a passport ink stamp; a developing Polaroid; a brass luggage tag; a mechanical airport split-flap board).
2. **Concept B — Playful Interactive Toy**
   - Makes the user *physically drive* the reveal or completion through gesture, tension, or sensors (e.g., drag-to-tear along a perforated seam with articulated SVG scissors; scratch-off metallic foil revealing a reward; pull-down spring lever dispensing a gachapon capsule; tilt-driven specular hologram; flickable card deck with realistic inertia).
3. **Concept C — Wild Rule-Breaker**
   - Deliberately breaks safe mobile/web app conventions for maximum screenshot and screen-recording virality (e.g., a continuous camera zoom-out from a live printing artifact into an editorial hand-holding-phone stage; a mischievous 4th-wall physics break where over-yanking tears the paper and leaves a jagged scrap with a witty quip; a diegetic machine/instrument panel replacing a standard modal).

Present each concept crisply in 5 fields:
- **Metaphor / Object:** What physical thing or world it evokes
- **Signature Choreography:** The exact visual + gesture + haptic sequence
- **Secret Toy / Easter Egg:** What happens if the user drags, shakes, tilts, over-pulls, or taps curiously
- **Why It Hooks Users:** Why someone would replay or screen-record this
- **Build Blueprint:** Concrete tech stack primitives (SVG layers, Reanimated/Canvas/Shaders, haptics) — only pitch things you can engineer to 100% fidelity

Ask the user to pick **A, B, C, or a remix** (e.g. "A with C's easter egg"), then build it with zero shortcuts.

---

### Phase 3: Build with the 5-Layer Tactile Craft Stack

Read [references/tactile-cookbook.md](references/tactile-cookbook.md) for proven physical-illusion recipes and [references/platform-primitives.md](references/platform-primitives.md) for stack-specific implementation details.

Every showpiece you build MUST deliver all 5 layers:

#### Layer 1 — True Layered Material Geometry
- Build real physical occlusion, never flat stickers:
  - Example: A dispenser slot needs **3 z-layers** — Back housing + recessed bevel + dark throat behind the paper, moving paper casting a top drop-shadow, and a **clipped front top overhang lip** in front of the paper so the artifact physically emerges from inside the slot.
  - Example: A tearable ticket needs **two separate die-cut perforation caps** (upper cap attached to the body, lower cap attached to the detachable stub) so when cut or torn, the two halves cleanly separate with crisp notched corners instead of faking a line over one box.
- Draw crisp geometry in vector/Canvas/Skia/SVG (`clipPath`, bevel gradients, dashed perforations, serrated teeth, engraved ink stamps, specular metal gleams) — never blurry low-res PNGs or generic emoji icons.

#### Layer 2 — Real Physics, Gestures & Sensors
- Drive motion on the UI/compositor thread with real spring dynamics (`damping`, `stiffness`, `mass`) and exponential arrival curves — never linear slides or sluggish CSS ease-ins.
- Add physical responsiveness where the platform supports it:
  - **Tilt / Pointer Specular Sheen:** Gyroscope/rotation sensor on mobile or pointer-tracked 3D tilt + moving light highlight on web so metallic foil, glass, and glossy paper feel alive in the user's hand.
  - **Gesture Resistance & Thresholds:** Rubber-band resistance when pulling, snapping cleanly once past a tear/cut/trigger velocity or distance threshold.

#### Layer 3 — Multi-Stage Choreography + Haptic Rhythm
- Choreograph arrival in distinct, crisp beats (e.g., feed out in micro-steps → slight overshoot settle → ink stamp slam or scissor snip → foil glint sweep), keeping total time tight (`600–1400ms`) so it feels snappy, never slow or blocking.
- Pair every physical beat with **matched haptics** (mobile) or tactile micro-feedback (web):
  - Soft rhythmic ticks during mechanical feed/scroll
  - Crisp light/medium impact on detents and scissor snips
  - Heavy thud on stamp slam or snap/tear
  - Success notification at final settle
- Always honor `useReduceMotion()` / `prefers-reduced-motion` with a clean, instant-feeling fallback that preserves the visual artifact without aggressive motion.

#### Layer 4 — The Secret Toy (Curiosity Reward)
- Hide **at least one genuinely playful, discoverable interaction** that rewards users who poke, yank, shake, tilt, or tap the artifact:
  - Over-pulling/whipping a hanging receipt rips it clean out of the slot, leaves a jagged torn paper scrap poking out of the mouth, flashes the printer LED red, shows a witty quip, and offers a crisp `"Reprint"` button.
  - Tapping a stamped pass adds subtle ink micro-bounce or reveals a playful flight/trip serial detail.
  - Re-tapping a capsule/card lets you spin, flip, or re-roll it with tactile clicks.
- Never let the easter egg destroy real user data or block the primary task — recovery is always 1 tap away.

#### Layer 5 — Functional & Dark-Mode Honesty
- **Real content stays crystal clear:** Money totals and figures use `tabular-nums`, QR codes stay high-contrast and scannable, primary CTAs remain obvious with `44pt/48dp` touch targets, and accessibility labels describe the actual content/action.
- **Dark Mode is a real dark material, not an inversion:** Turn brushed aluminum into dark-anodized gunmetal, warm thermal paper into rich charcoal/ivory contrast or dimly lit card stock, and soft daylight foil into subtle specular sheen on obsidian.

---

### Phase 4: Verify Every Seam Visually

Illusions fail at 1-pixel misalignments (clipped shadows, mismatched notch radii, cut lines floating 2px off the seam, text colliding with a stamp).
- Inspect the rendered component across **resting**, **mid-choreography**, **completed/cut/stamped**, **easter-egg**, and **Light + Dark** states using the harness's device or preview tools.
- Tighten any seam, shadow falloff, z-index clip, or timing lag before finishing.

---

## Bundled References

- [references/metaphor-library.md](references/metaphor-library.md) — 12-domain physical artifact & interactive toy vault to spark divergent concepts.
- [references/tactile-cookbook.md](references/tactile-cookbook.md) — Concrete engineering recipes for 3-layer occlusion slots, split die-cut perforations, articulated SVG scissors, gyro/pointer foil sheen, jagged procedural tears, and ink stamps.
- [references/platform-primitives.md](references/platform-primitives.md) — Native 60/120fps physics, vector, shader, sensor, and haptic primitives for React Native/Expo, Web, SwiftUI, Jetpack Compose, and Flutter.
