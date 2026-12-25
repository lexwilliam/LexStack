# Cross-Platform Tactile Primitives Reference

Always use UI-thread animation, crisp vector/canvas drawing, and real platform haptics so the signature moment runs at a locked 60/120fps.

---

## 1. React Native / Expo
- **Motion & Physics:** `react-native-reanimated` (`useSharedValue`, `useAnimatedStyle`, `withSpring`, `withTiming`, `withSequence`, `withRepeat`, `useFrameCallback`, `useReducedMotion`).
- **Gestures:** `react-native-gesture-handler` (`Gesture.Pan()`, `Gesture.Tap()`, `GestureDetector`).
- **Sensors:** `useAnimatedSensor(SensorType.ROTATION)` or `SensorType.GYROSCOPE` from `react-native-reanimated` for zero-bridge-overhead tilt sheen.
- **Vector / Masks / Shaders:** `react-native-svg` (`ClipPath`, `LinearGradient`, `Mask`, `Path` arcs for notches/perforations) and `@shopify/react-native-skia` for scratch-off masks, blur/noise grain, and custom shaders.
- **Character / Interactive Rigs:** `rive-react-native` for stateful interactive mascots/characters reacting to inputs.
- **Haptics:** `expo-haptics` (`impactAsync(Light|Medium|Heavy)`, `selectionAsync()`, `notificationAsync(Success|Warning)`). Always wrap calls in `Platform.OS !== "web"` + `try/catch` and respect Reduce Motion.

## 2. Web (React, Next.js, Vue, Svelte, Vanilla)
- **Motion & Physics:** `motion` (Framer Motion) spring physics, Web Animations API (WAAPI), or `requestAnimationFrame` damped spring integrator (`stiffness`, `damping`, `mass`). Never drive drag/tilt physics with sluggish CSS `transition: all 0.3s ease`.
- **Gestures & 3D Tilt:** Pointer Events (`onPointerDown` / `Move` / `Up` + `setPointerCapture`), `touch-action: none` on drag surfaces, CSS `perspective` + `transform: rotateX(...) rotateY(...) translateZ(...)` with `will-change: transform` scoped only to the active element.
- **Vector / Masks / Scratch-Off:** Inline SVG `<clipPath>`, `<mask>`, `<feTurbulence>` ONLY for subtle paper/foil micro-texture if intentional, HTML5 `<canvas>` with `destination-out` for scratch-off reveals, CSS `mix-blend-mode: soft-light` / `overlay` for metallic specular glints.
- **Tactile Feedback:** Optional subtle synthesized Web Audio API clicks/snips (unlocked cleanly on user gesture, muted by default or tiny non-intrusive volume) + `navigator.vibrate?.(10)` where supported.
- **Accessibility:** Honor `@media (prefers-reduced-motion: reduce)`, keep real DOM text/buttons accessible to screen readers and keyboard (`Tab`, `Enter`, `Space`), and never trap scroll on touch devices.

## 3. iOS Native (SwiftUI / UIKit)
- **Motion & Physics:** SwiftUI `.spring(duration:bounce:)`, `PhaseAnimator`, `KeyframeAnimator`, `matchedGeometryEffect` for continuous handoffs, `TimelineView(.animation)` for continuous sheen/physics.
- **Gestures & Sensors:** `DragGesture` with `predictedEndTranslation` for flick/rip velocity; `CoreMotion` (`CMMotionManager` deviceMotion attitude roll/pitch) for foil tilt.
- **Vector / Masks / Shaders:** SwiftUI `Canvas`, custom `Shape` (`Path` with `addArc` for die-cut notches), `.clipShape()`, `.mask()`, and Metal shaders via `.colorEffect()` / `.layerEffect()` (iOS 17+) for true holographic foil & paper grain.
- **Haptics:** `.sensoryFeedback()` (iOS 17+) for standard beats; `CoreHaptics` (`CHHapticEngine` + `CHHapticPattern`) for custom multi-tick thermal printing or scissor-snip sequences!
- **Accessibility:** Honor `@Environment(\.accessibilityReduceMotion)`.

## 4. Android Native (Jetpack Compose)
- **Motion & Physics:** `Animatable`, `spring(dampingRatio, stiffness)`, `updateTransition`, `SharedTransitionLayout` for seamless handoffs.
- **Gestures & Sensors:** `Modifier.pointerInput` with `detectDragGestures` + `VelocityTracker`; `SensorManager` (`TYPE_ROTATION_VECTOR`) for tilt reflections.
- **Vector / Masks / Shaders:** `Canvas` / `Modifier.drawWithCache` (`Path` arcs, `clipPath`, `BlendMode.Clear` inside `CompositingStrategy.Offscreen` for real punch holes & scratch-off masks), and Android 13+ AGSL `RuntimeShader` via `ShaderBrush`.
- **Haptics:** `LocalHapticFeedback.current` for standard taps; `VibrationEffect.startComposition()` (`PRIMITIVE_TICK`, `PRIMITIVE_CLICK`, `PRIMITIVE_THUD`) for rich mechanical sequences on Android 11+.
- **Accessibility:** Respect `Settings.Global.ANIMATOR_DURATION_SCALE`.

## 5. Flutter
- **Motion & Physics:** `AnimationController` + `SpringSimulation`, `Hero` / custom `PageRouteBuilder` for continuous transitions.
- **Gestures & Sensors:** `GestureDetector` (`onPanUpdate` / `onPanEnd` velocity) + `sensors_plus` gyroscope stream.
- **Vector / Masks / Shaders:** `CustomPainter` + `Path` + `ClipPath` (`PathOperation.difference` for real punch holes), `BlendMode.clear` inside `canvas.saveLayer` for scratch-off, and `FragmentProgram` GLSL shaders for metallic sheen.
- **Haptics:** `HapticFeedback.selectionClick()`, `lightImpact()`, `mediumImpact()`, `heavyImpact()`.
- **Accessibility:** Honor `MediaQuery.disableAnimationsOf(context)`.
