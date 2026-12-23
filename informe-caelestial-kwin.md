# Bringing Caelestia (Quickshell) animations to KDE Plasma as a desktop effect

Date: 2026-12-23. Feasibility research, without a prototype built yet.

## Short conclusion

Yes, but only the **compositor window** part (open, close, minimize,
maximize, popups), not the shell UI (bar, launcher, notifications,
Hyprland workspaces).

The route that satisfies "install an effect like those in the KDE Store"
is a **JS** effect in the style of Kinetic. Caelestia's curve fidelity
will be approximate: KWin in JS only accepts named `QEasingCurve` curves,
not custom Bézier curves. If the exact curve is wanted, a **C++** effect
is needed, which can build `QEasingCurve::BezierSpline`, but it has to
be compiled.

## What can and cannot be brought over

| Caelestia part | As a KWin effect? |
|---|---|
| Open/close windows (Hyprland `windowsIn`/`windowsOut`) | Yes: `effects.windowAdded` / `effects.windowClosed` + `animate()` |
| Minimize/maximize | Yes, same mechanism as Kinetic (`kinetic_squash`, `kinetic_maximize`) |
| Popups / layers (`layerIn`/`layerOut`) | Partial: KWin popups (`kinetic_fadingpopups`), not Hyprland layers |
| Quickshell bar, launcher, notifications, OSD | No: it is Plasma/Quickshell UI, not the compositor |
| Hyprland workspace switching | Not as-is: in KWin it is another effect (desktop switching) |
| Caelestia Material 3 colors/tokens | Out of scope: that would be a Plasma theme, not an effect |

## Evidence in the current KWin source

Verification clone: `/tmp/opencode/kwin-probe` (current branch when researching).

### JS: `animate()` only accepts `QEasingCurve::Type` (a number)

- `src/scripting/scriptedeffect.cpp:92-98`: the object form of `animate()`
  reads `curve` only if `isNumber()` and stores it as `QEasingCurve::Type`.
- `src/scripting/scriptedeffect.cpp:477-488`: the legacy form
  `animate(window, ..., int curve, ...)` calls `qec.setType(...)` if
  `curve < QEasingCurve::Custom`, or a special `GaussianCurve`. Nothing else.
- Consequence: passing `QEasingCurve.BezierSpline` (45) from JS only
  selects the type, with no way to add segments with
  `addCubicBezierSegment()`. There is no JS API for control points.

### C++: the engine does support custom Bézier curves

- `src/effect/animationeffect.h:387`: `animate(..., const QEasingCurve &curve, ...)`.
- `src/effect/animationeffect.cpp:264`: `animation.timeLine.setEasingCurve(curve)`.
- `src/effect/timeline.cpp:195-198`: `TimeLine::setEasingCurve(const QEasingCurve &)`
  stores the complete object.
- So a C++ effect can do `QEasingCurve(QEasingCurve::BezierSpline)`
  + `addCubicBezierSegment()` with Caelestia's exact points, including
  multi-segment ones (e.g. `emphasized`, 12 values = 2 segments of 6).

### Declarative QML: discarded for this

- `examples/quick-effect/package/contents/ui/main.qml` is a `SceneEffect`
  with a per-screen `delegate`: a full-screen takeover per monitor,
  with `ScreenEdgeHandler`/`ShortcutHandler`. There is no per-window hook
  nor `animate()` in that API. It suits overlays, not opening/closing windows.

## Caelestia's curves and their mapping to JS

Values from `plugin/src/Caelestia/Config/tokens.hpp` (Caelestia shell) and
`hypr/hyprland/animations.lua`:

- Durations: small 200, normal 400, large 600, extraLarge 1000;
  expressiveSpatial 350/500/650 (fast/default/slow);
  expressiveEffects 150/200/300.
- `emphasizedDecel` `{0.05, 0.7, 0.1, 1}` (open, `windowsIn`)
- `emphasizedAccel` `{0.3, 0, 0.8, 0.15}` (close, `windowsOut`)
- `standard` `{0.2, 0, 0, 1}` (movement)
- `expressive*Spatial` with `y > 1` (e.g. `{0.42, 1.67, 0.21, 0.9}`):
  overshoot / slight bounce.
- `expressive*Effects` without overshoot (`y ≈ 0.8–0.94`).

Approximate mapping to named Qt types (shape approximation, not
numerically measured; it will lose part of the "expressive" character):

| Caelestia | JS (`QEasingCurve`) | Suggested duration |
|---|---|---|
| emphasizedDecel (open) | `OutQuart` (alternative: `OutCubic`, as Kinetic uses `OutExpo`) | 400 ms |
| emphasizedAccel (close) | `InQuart` / `InCubic` | 200 ms |
| standard (move) | `InOutCubic` | 400 ms |
| expressiveSpatial (overshoot) | `OutBack` | 500 ms |
| expressiveEffects | `OutCubic` / `OutQuart` | 200 ms |

`animationTime(ms)` respects KWin's global animation speed setting,
as Kinetic already does.

## Recommended route

1. **Phase 1 — JS prototype** (no compiling, installable with
   `kpackagetool6 --type KWin/Effect` and publishable in the KDE Store, like
   Kinetic): `caelestial/` package with `metadata.json`
   (`X-Plasma-API: javascript`) and `contents/code/main.js` with
   `windowAdded`/`windowClosed`, animating `Effect.Scale` + `Effect.Opacity`
   (and `Effect.Translation` if appropriate) with the table's
   curves/durations. Then verify the minimize/maximize hooks and whether
   `X-KWin-Exclusive-Category` as in Kinetic is appropriate.
2. **Phase 2 (only if fidelity matters) — C++ effect**: same design, but
   building `QEasingCurve::BezierSpline` with the exact points from
   `tokens.hpp`. Cost: compiling against the Qt/KF6 of the Plasma version,
   and distributing a binary or build script. It is no longer "download and enable".

## Risks / unverified

- The curve mapping is qualitative; it would need to be checked by eye in
  real Plasma (no prototype has been installed or run).

## Appendix: Plasma 6.8.4 defaults vs. Caelestia vs. Kinetic (verified in source)

Source: KWin tag `v6.8.4` (`src/plugins/*/package/contents/code/main.js` and
`metadata.json`). Only named `QEasingCurve` curves; if an `animate()` does not
declare `curve`, the default is `Linear` (`scriptedeffect.cpp`).

| Plasma 6.8.4 effect | Enabled by default | Open | Close / rest |
|---|---|---|---|
| `scale` | Yes (`toplevel-open-close-animation`) | `OutCubic`, 200 ms, scale 0.8 + opacity | `InCubic`, 200 ms |
| `fade` | No | Implicit `Linear`, 150 ms | `OutQuart`, 600 ms (150×4) |
| `maximize` (Stretch) | Yes | `OutCubic`, 250 ms | — |
| `squash` | Yes | Minimize `InCubic`, 250 ms; unminimize `OutCubic`, 250 ms | — |
| `fadingpopups` | Yes | `Linear`, 150 ms | `OutQuart`, 600 ms (150×4) |
| `fullscreen` | Yes | `OutCubic`, 250 ms | — |

RMSE against Caelestia's Bézier curve (normalized time, 401 points;
lower = more similar):

| Action | Plasma 6.8 | Kinetic |
|---|---|---|
| Open (`emphasizedDecel`) | `OutCubic`: 0.1722 | `OutExpo`: **0.0496** |
| Close (`emphasizedAccel`) | `InCubic`: **0.0246** | `Linear`: 0.2694 |
| Move/maximize (`standard`) | `OutCubic`: **0.0393** | `OutExpo`: 0.1573 |
| Popups (`expressiveDefaultEffects`) | `Linear` entry: 0.2884 | `OutCubic`: **0.0211** |

Reading: Plasma already uses, for closing and movement, the named curve
closest to Caelestia; its weak point is opening (too "smooth" against
`emphasizedDecel`) and popups. Kinetic wins on opening and popups, but
loses on closing and movement. A "Caelestia" JS effect should take `OutExpo`
for opening, `InCubic` for closing, `OutCubic` for move/maximize and `OutCubic`
for popups — exactly the numeric mapping already calculated. Chart:
`curvas-neianimations.png` (with the NeiAnimations series added).
- Exact behavior with Wayland vs XWayland windows, and exclusivity with
  other open/close effects, to verify in Phase 1.
- Multi-segment `emphasized` is only reproducible in C++; in JS it is lost.

## Verified installation (2026-12-23)

Generated with `/tmp/opencode/build_caelestial.py` from Kinetic and
installed in `~/.local/share/kwin/effects/caelestial_*` (not in
`kwin/scripts/`: `scriptedeffect.cpp:177` looks for
`kwin/effects/<id>/contents/code/main.js`).

Persistence in `~/.config/kwinrc` `[Plugins]` (KWin opens `kwinrc`,
`main.cpp:86`): `caelestial_{scale,maximize,squash,fadingpopups}Enabled=true`
and `scale/maximize/squash/fadingpopupsEnabled=false`. Note: `kwriteconfig6`
without `--file` writes to `kdeglobals`, not to `kwinrc`.

Verified live (Wayland, Plasma 6.8.4): `isEffectLoaded` = `true` for
the 4 `caelestial_*` and `false` for the built-ins; `node --check` OK on the
4 `main.js`; opening and closing a real Kate window without JS errors in
the `plasma-kwin_wayland` journal. Persistence after a KWin restart had
not been tested by restarting the compositor, but it depends only on the
`[Plugins]` keys already written and read with `kreadconfig6 --file kwinrc`.

Update (2026-12-23, after restart): `systemctl --user restart
plasma-kwin_wayland` (new PID 96516, 23:13:38) automatically reloaded the
4 `caelestial_*` (`isEffectLoaded=true`) and left the built-ins at `false`.
Before the restart, maximize/unmaximize and minimize/unminimize were
exercised with a KWin script (`setMaximize` + `minimized`) and a popup
with `notify-send`, without JS errors in the journal; a Kate window opened
and closed after the restart also produced no errors.

Full rename (2026-12-23): the 4 effects go from `caelestial_*` to
`nei_{scale,maximize,squash,fadingpopups}` (visible name
"NeiAnimations …"), without changing curves or durations. Unloaded hot,
installed in `~/.local/share/kwin/effects/nei_*`, `caelestial_*Enabled`
keys removed from `kwinrc` and `nei_*Enabled=true` written, and reloaded:
`isEffectLoaded=true` for the 4 and `isEffectSupported=true`.
Source package: `nei-animations/` (generated by
`/tmp/opencode/build_caelestial.py`, renamed in its output).
