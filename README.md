# NeiAnimations

Self-contained window effects for KWin (Plasma 6): they do not depend on
any other project. Each effect is a KWin/Effect package with
`contents/code/main.js` and `metadata.json`.

| Effect | ID | Animation |
|---|---|---|
| Open/close | `nei_scale` | Open: scale `OutBack` 500 ms + opacity `OutCubic` 200 ms · Close: `InCubic` 200 ms |
| Maximize | `nei_maximize` | `OutCubic` 600 ms |
| Minimize | `nei_squash` | Minimize: `InCubic` 300 ms · Unminimize: `OutExpo` 500 ms |
| Popups | `nei_fadingpopups` | `OutCubic` 200 ms |

All have `EnabledByDefault: false`: they must be enabled explicitly.

## Curves vs. stock Plasma

The curves you get when installing NeiAnimations (purple) compared with
stock Plasma 6.8.4, Caelestia (reference Bézier curves) and Kinetic.
Each panel shows the curve and the real duration of each effect:

![NeiAnimations curves vs. stock Plasma 6.8.4, Caelestia and Kinetic](curvas-neianimations.png)

## Installation

```sh
cp -r nei-animations/nei_* ~/.local/share/kwin/effects/
for id in nei_scale nei_maximize nei_squash nei_fadingpopups; do
  kwriteconfig6 --file kwinrc --group Plugins --key "${id}Enabled" --type bool true
  qdbus-qt6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect "$id"
done
```

To replace the built-in effects, also disable `scale`, `maximize`,
`squash` and `fadingpopups` in `kwinrc` (`<id>Enabled=false`) and unload
them with `unloadEffect`.

## Development

`nei-animations/` is the source of truth: edit the `main.js` and
`metadata.json` files directly, verify with `node --check`, and copy them
again to `~/.local/share/kwin/effects/` (no generation step).

See `NOTICE.md` for the historical origin and `informe-caelestial-kwin.md`
for the curve analysis (a research document, not a dependency).

## Acknowledgements

This work builds on other projects, and we thank them:

- **[Kinetic](https://github.com/gurrgur/kwin-effects-kinetic)**:
  the JS window effects NeiAnimations builds on.
- **[Caelestia](https://github.com/caelestia-dots/caelestia)** (and its
  Hyprland configuration): the reference curves and durations that
  inspired NeiAnimations' animations.
