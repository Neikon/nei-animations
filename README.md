# NeiAnimations

<p align="center">
  <img src="nei-animations-logo.svg" alt="NeiAnimations logo" width="128">
</p>

Caelestia-inspired window animations for KWin (Plasma 6). Four independent,
self-contained JS effects: no dependency on Kinetic, Caelestia or any other
project. Window animations only — shell UI and workspace/layer animations
are out of scope.

| Effect | ID | Replaces (built-in) | Animation |
|---|---|---|---|
| Scale | `nei_scale` | `scale` (exclusive) | Open: scale `OutBack` 500 ms + opacity `OutCubic` 200 ms · Close: `InCubic` 200 ms |
| Maximize | `nei_maximize` | `maximize` (exclusive) | `OutCubic` 600 ms |
| Squash | `nei_squash` | `squash` (exclusive) | Minimize: `InCubic` 300 ms · Unminimize: `OutExpo` 500 ms |
| Fading popups | `nei_fadingpopups` | `fadingpopups` (not exclusive) | `OutCubic` 200 ms |

All four ship with `EnabledByDefault: false` — enable them explicitly.
Curves and durations are hardcoded in `main.js`; there are no settings.

## Curves vs. stock Plasma

![NeiAnimations curves vs. stock Plasma 6.8.4, Caelestia and Kinetic](curvas-neianimations.png)

The purple curve is NeiAnimations, compared against stock Plasma 6.8.4,
Caelestia reference curves and Kinetic. The curves and durations were chosen
by numerically comparing (RMSE) Caelestia's Bézier curves with Qt's named
easing curves — see `informe-caelestial-kwin.md`.

## Requirements

- Plasma 6 (KWin with JS effects).
- No other projects required to install or develop.

## Installation

### Option A — KDE Store (recommended)

Each effect is a separate KDE Store product:

- [NeiAnimations Scale](https://store.kde.org/p/2385162) — `nei_scale`
- [NeiAnimations Maximize](https://store.kde.org/p/2385163) — `nei_maximize`
- [NeiAnimations Squash](https://store.kde.org/p/2385164) — `nei_squash`
- [NeiAnimations Fading Popups](https://store.kde.org/p/2385165) — `nei_fadingpopups`

Install each one from **System Settings → Window Management → Desktop
Effects** using the **Get New…** button, then enable them:

- On Plasma 6.4+, select Scale, Maximize and Squash in **System
  Settings → Animations** (Window open/close, Window maximize, Window
  minimize) and enable Fading Popups in **Desktop Effects**.
- On Plasma 6 before 6.4, enable all four in **Desktop Effects**.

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
Then enable each effect as in Option A.

### Option C — manual install from source

```sh
cp -r nei-animations/nei_* ~/.local/share/kwin/effects/
for id in nei_scale nei_maximize nei_squash nei_fadingpopups; do
  kwriteconfig6 --file kwinrc --group Plugins --key "${id}Enabled" --type bool true
  qdbus-qt6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect "$id"
done
```

### Replacing the built-ins

`nei_scale`, `nei_maximize` and `nei_squash` use exclusive KWin categories,
so disable the built-in of the same category before enabling the replacement
(`scale`, `maximize`, `squash`). `nei_fadingpopups` has no exclusive
category: disable the built-in `fadingpopups` too if you want to replace it,
otherwise both animate popups. To disable a built-in, set
`<id>Enabled=false` in `kwinrc`, unload it — unloading applies immediately,
no KWin restart:

```sh
qdbus-qt6 org.kde.KWin /Effects org.kde.kwin.Effects.unloadEffect scale
```

## Uninstall

If installed from the KDE Store, uninstall each effect from the same
**Get New…** dialog in **Desktop Effects**. If installed from a tarball, remove
each effect with `kpackagetool6 --type KWin/Effect --remove <id>`; if installed
manually, delete `~/.local/share/kwin/effects/nei_*`. Then set `<id>Enabled=false`
in `kwinrc`, unload each effect with `unloadEffect`, and re-enable the
built-ins you replaced.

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

See `NOTICE.md` for the historical origin (provenance, not a dependency) and
`informe-caelestial-kwin.md` for the curve analysis behind the defaults.

## Acknowledgements

- **[Kinetic](https://github.com/gurrgur/kwin-effects-kinetic)** — the JS
  window effects this work derives from historically (see `NOTICE.md`).
- **[Caelestia](https://github.com/caelestia-dots/caelestia)** (and its
  Hyprland configuration) — the reference curves and durations that inspired
  the animations.

## License

GPL-2.0-or-later. See `NOTICE.md` for provenance.
