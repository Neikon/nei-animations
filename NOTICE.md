# Attribution notice

The `nei_*` effects in this repository are independent,
self-contained code: they require neither Kinetic, nor Caelestia, nor
any other project to install or develop.

Historical origin (not a dependency):

- The `main.js` files were derived from the KWin JS effects (KDE Plasma),
  distributed by the `kwin-effects-kinetic` project. They retain their
  SPDX headers (`GPL-2.0-or-later`) and original authorship.
- The curves and durations were chosen by numerically comparing (RMSE)
  the Caelestia/Hyprland Bézier curves with the named `QEasingCurve`
  curves; no Caelestia or Hyprland code is included in this repository.
  See `informe-caelestial-kwin.md` (historical research document).

NeiAnimations' own changes are: names/IDs, curves, durations, and the
fix of the `snappyness` → `snappiness` typo in `nei_maximize`.
