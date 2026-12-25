# Tactile Craft Engineering Cookbook

Concrete, battle-tested recipes for building physical UI illusions that hold up at 60/120fps and pixel-level inspection.

---

## Recipe 1: The 3-Layer Dispenser / Printer Slot (True Physical Occlusion)

Why most fake "printing receipt" animations look cheap: the paper slides down from *below* a flat black bar, so it visibly teleports out of thin air instead of emerging from *inside* the slot.

**The 3-Layer Stack:**
1. **Layer 1 — Back Housing (`zIndex: 1`):** Full machined plate (3-stop metallic linear gradient) + recessed bevel rim + deep pitch-black throat cavity. The paper will physically drape **over** the lower lip of this layer.
2. **Layer 2 — Emerging Artifact (`zIndex: 2`, clipped container `overflow: hidden` starting at `SLOT_EMERGE_Y`):**
   - Translates smoothly downward from `-contentHeight` to `0` using stepped micro-feeds or spring physics.
   - Carries a **top cast shadow gradient** (`18px` tall, `rgba(0,0,0,0.34) -> 0`) pinned to the paper's entry point so the dark throat visibly casts depth onto the paper.
3. **Layer 3 — Front Overhang Lip (`zIndex: 3`, `pointerEvents: none`):**
   - Identical housing SVG **clipped vertically at `SLOT_EMERGE_Y`** (`<ClipPath><Rect y="0" height={SLOT_EMERGE_Y + 0.5} /></ClipPath>`).
   - Sits *in front* of the paper so the upper rim, specular top highlight, tear-bar gleam, and live status LED (`emerald` ready / `amber` printing / `crimson` jammed or ripped) physically overlap the emerging sheet.

**Playful Easter Egg (Whip-to-Rip):**
- Attach a pan gesture to the hanging paper with damped stretch (`translationY`, subtle rotation proportional to `translationX`).
- If pull distance or flick velocity exceeds threshold:
  1. Fire heavy impact haptic (`ImpactFeedbackStyle.Heavy`).
  2. Animate the sheet flying away with velocity + spin.
  3. Reveal a procedurally generated **jagged `TornPaperScrapSvg`** poking out of the slot mouth (`Layer 2`).
  4. Flip the slot LED to crimson, display a rotating witty quip, and offer a 1-tap `"Reprint"` action that retracts the scrap and feeds a fresh sheet.

---

## Recipe 2: Split Die-Cut Perforated Ticket + Articulated Scissors Cut

Why most fake tickets fail: drawing a dashed line and two background-colored circles on top of a single card breaks the moment you try to detach the stub or render over a textured/gradient background.

**The Split-Cap Geometry:**
1. **Main Ticket Body + `UpperPerforationCap`:** An SVG cap (`height = NOTCH_RADIUS + 1`) whose bottom-left and bottom-right corners have quarter-circle SVG arc cutouts (`A r r 0 0 0 ...`) and a dashed perforation line along the bottom seam.
2. **`LowerPerforationCap` + Detachable Stub:** A separate animated view directly beneath (`marginTop: -1` before cut) with matching top-left and top-right quarter-circle arc cutouts.
3. **Articulated 2-Blade SVG Scissors (`AnimatedScissors`):**
   - Render **two independent animated blade+handle SVG layers** sharing the exact same pivot coordinate `(cx, cy)` plus a static center screw rivet.
   - Animate `bladeAngle` oscillating (`0° -> 18° -> 2°`) with `withRepeat` / keyframes while translating the scissors cleanly from left notch to right notch along the seam.
   - Fire light haptic snips on each blade closure!
4. **Detachment Physics:**
   - Behind the advancing scissors, reveal a clean cut edge.
   - The moment the blades clear the right edge: fire a crisp medium haptic, drop the lower stub with downward translation + gentle rotation (`6–12°`) + opacity fade, leaving the main pass cleanly snipped!

---

## Recipe 3: Gyroscope / Pointer-Tracked Holographic Foil Sheen

Makes passes, membership cards, badges, and collectible avatars feel physically metallic in the user's hand.

- **Input signal:**
  - **Mobile:** Tilt/rotation sensor (`useAnimatedSensor(SensorType.ROTATION)` or `GYROSCOPE` on UI thread) clamped to `[-1, 1]` on pitch and roll. Fallback to gentle idle shimmer sweep on simulators without sensors.
  - **Web:** Normalized pointer position `((e.clientX - rect.left) / rect.width) * 2 - 1` (and `DeviceOrientationEvent` on mobile web), smoothly interpolated with lerp/spring.
- **Visual layers:**
  1. Subtle 3D tilt (`perspective: 900px`, `rotateX(±6deg)`, `rotateY(±8deg)` — keep angles restrained so text stays sharp!).
  2. Moving diagonal **specular highlight band** (`linear-gradient(115deg, transparent 30%, rgba(255,255,255,0.28) 48%, rgba(255,255,255,0.06) 54%, transparent 70%)`) translated across the card surface proportionally to tilt/pointer.
  3. Optional micro-prismatic tint (`mix-blend-mode: soft-light` or low-opacity multi-stop rainbow gradient at `0.12–0.18` opacity) for VIP/collectible cards — never blinding neon!

---

## Recipe 4: Organic Rubber Ink Stamp Slam

Turns boring `"Completed"` / `"Paid"` / `"Verified"` status pills into a visceral moment of closure.

- **Geometry:** Circular double-ring SVG seal with radial tick marks, slightly rotated (`-8°` to `-14°`), curved stars/emblem, and crisp uppercase center text (`SETTLED`, `BOARDED`, `VERIFIED`).
- **Slam Choreography:**
  1. Start scaled up (`scale: 2.1`, `opacity: 0`, slight over-rotation `-22°`).
  2. Slam down rapidly (`160ms` ease-in-out / crisp spring `damping: 16, stiffness: 320`) to `scale: 1.0`, `opacity: 0.88`, final resting angle `-10°`.
  3. Trigger a subtle `1.5px` micro-recoil on the underlying paper/pass + **heavy haptic thud** (`ImpactFeedbackStyle.Heavy`) at the exact contact frame!

---

## Recipe 5: Continuous Shared-Element / Camera Zoom-Out Choreography

Eliminates jarring screen cuts during onboarding, launch, and task completion.

- **Shared Progress Driver:** Drive both the outgoing showpiece and incoming copy/CTAs from a **single shared progress value (`0 -> 1`)** so there is zero layout shift and zero seam between phases.
- **Example (First-Split Showpiece):**
  1. Frame 1 (`progress = 0`): Viewport is zoomed tightly onto the live printing receipt emerging from the slot.
  2. Frame 2 (`progress: 0 -> 1`): Camera smoothly pulls back (`scale: 1.85 -> 1.0`, `translateY`) revealing the editorial phone-in-hand frame around the exact same live screen, while headline + CTA fade/slide into their pre-reserved space (`pointerEvents` enabled only once `progress > 0.85`).

---

## Recipe 6: Tactile Scratch-Off Foil & Punch Holes

- **Scratch-Off Foil (Web Canvas / RN Skia / SwiftUI Canvas):**
  - Draw a brushed metallic foil layer over the hidden reward/message.
  - On pointer/pan move, erase along the stroke path using `globalCompositeOperation = "destination-out"` (Canvas) or `BlendMode.clear` (Skia/Compose/Flutter) with a soft-edged circular brush + soft tick haptics every `24px` of travel.
  - Once >55% of the reveal zone is cleared, smoothly dissolve the remaining foil with a success haptic!
- **Real Die-Cut Punch Holes:**
  - Use an SVG `<Mask>` or `fill-rule="evenodd"` compound path (outer rectangle minus inner hole circles) so punched holes genuinely reveal the real background beneath the card rather than painting fake grey dots on top.
