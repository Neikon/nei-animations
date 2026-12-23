# NeiAnimations

<p align="center">
  <img src="nei-animations-logo.svg" alt="NeiAnimations logo" width="128">
</p>

Caelestia-inspired animations for KDE Plasma 6. Install the effects you want:
Scale for opening and closing windows, Maximize for maximizing and restoring
them, Squash for minimizing and restoring them, and Fading Popups for popup
transitions.

## Demo

<video controls src="neianimations-demo.mp4"></video>

[Download the demo video](neianimations-demo.mp4)

## Installation

### Option A — KDE Store (recommended)

Each effect is a separate KDE Store product:

- [NeiAnimations Scale](https://store.kde.org/p/2385162) — `nei_scale`
- [NeiAnimations Maximize](https://store.kde.org/p/2385163) — `nei_maximize`
- [NeiAnimations Squash](https://store.kde.org/p/2385164) — `nei_squash`
- [NeiAnimations Fading Popups](https://store.kde.org/p/2385165) — `nei_fadingpopups`

In **System Settings → Window Management → Desktop Effects**, select
**Get New…**, search for *NeiAnimations*, and install the effects you want.

### Enable the effects

The packages are disabled by default. After installing, apply your changes in
**System Settings**:

- **Plasma 6.4 and later:** In **Animations**, select NeiAnimations Scale
  under **Window open/close**, NeiAnimations Maximize under **Window maximize**,
  and NeiAnimations Squash under **Window minimize**, depending on what you
  installed.
- **Earlier Plasma 6 versions:** In **Desktop Effects**, enable NeiAnimations
  Scale, Maximize, or Squash in place of the corresponding built-in effects.

For popups, enable **NeiAnimations Fading Popups** in **Desktop Effects**.
Disable the built-in **Fading popups** in **Animations** on Plasma 6.4 and
later, or in **Desktop Effects** on earlier versions, to avoid overlapping fades.

### Restore Plasma's animations

In **Animations** on Plasma 6.4 and later, select the built-in **Scale**,
**Stretch**, or **Squash** in the categories you changed. On earlier Plasma 6
versions, switch back to **Scale**, **Maximize**, or **Squash** in
**Desktop Effects**.

To restore popup fading, disable **NeiAnimations Fading Popups** in
**Desktop Effects** and re-enable **Fading popups** where you disabled it.
Apply the changes.

### Option B — release tarballs

Download the per-effect tarballs from the
[v1.0 release](https://github.com/Neikon/nei-animations/releases/tag/v1.0)
and install each one:

```sh
kpackagetool6 --type KWin/Effect --install nei_scale-1.0.tar.gz
kpackagetool6 --type KWin/Effect --install nei_maximize-1.0.tar.gz
kpackagetool6 --type KWin/Effect --install nei_squash-1.0.tar.gz
kpackagetool6 --type KWin/Effect --install nei_fadingpopups-1.0.tar.gz
```

If an effect is already installed, use `--upgrade <file>` instead.
Then follow [Enable the effects](#enable-the-effects).

### Option C — manual install from source

From the repository root, copy the folder for the effect you want. For
example, to install Scale:

```sh
mkdir -p ~/.local/share/kwin/effects
cp -r nei-animations/nei_scale ~/.local/share/kwin/effects/
```

Reopen System Settings and follow [Enable the effects](#enable-the-effects).

## Uninstall

Follow [Restore Plasma's animations](#restore-plasmas-animations) for the
effects you plan to remove, then remove each package using the method you used
to install it:

- **KDE Store:** Uninstall it from **Get New…** in **Desktop Effects**.
- **Release tarball:** Run `kpackagetool6 --type KWin/Effect --remove <id>`.
  For example, use `nei_scale` for NeiAnimations Scale.
- **Manual copy:** Delete the folder for that effect inside
  `~/.local/share/kwin/effects/`. For example, delete
  `~/.local/share/kwin/effects/nei_scale` to remove Scale.

## Technical details

| Effect | ID | Replaces (built-in) | Animation |
|---|---|---|---|
| Scale | `nei_scale` | `scale` (exclusive) | Open: scale `OutBack` 500 ms + opacity `OutCubic` 200 ms · Close: `InCubic` 200 ms |
| Maximize | `nei_maximize` | `maximize` (exclusive) | `OutCubic` 600 ms |
| Squash | `nei_squash` | `squash` (exclusive) | Minimize: `InCubic` 300 ms · Unminimize: `OutExpo` 500 ms |
| Fading popups | `nei_fadingpopups` | `fadingpopups` (not exclusive) | `OutCubic` 200 ms |

Curves and durations are hardcoded in `main.js`; there are no settings.

### Curves vs. stock Plasma

![NeiAnimations curves vs. stock Plasma 6.8.4, Caelestia and Kinetic](curvas-neianimations.png)

The purple curve is NeiAnimations, compared against stock Plasma 6.8.4,
Caelestia reference curves and Kinetic. The curves and durations were chosen
by numerically comparing (RMSE) Caelestia's Bézier curves with Qt's named
easing curves. See the [curve analysis](informe-caelestial-kwin.md) for
the method and comparisons.

## Development

`nei-animations/` is the source of truth: edit `main.js` and `metadata.json`
directly (no generation step). Check syntax with `node --check` (requires
Node.js), then copy and load:

```sh
cp -r nei-animations/nei_scale ~/.local/share/kwin/effects/
qdbus-qt6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect nei_scale
```

`metadata.json` `Id` must match the directory name. The four effects are
independent: edit, check, load and ship only what changed.

## Acknowledgements

- **[Kinetic](https://github.com/gurrgur/kwin-effects-kinetic)** — the JS
  window effects this work derives from historically (see `NOTICE.md`).
- **[Caelestia](https://github.com/caelestia-dots/caelestia)** (and its
  Hyprland configuration) — the reference curves and durations that inspired
  the animations.

## License

GPL-2.0-or-later. See `NOTICE.md` for provenance.
