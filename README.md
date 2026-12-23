# NeiAnimations

Efectos de ventana para KWin (Plasma 6) inspirados en Caelestia/Hyprland,
basados en los efectos JS de Kinetic con curvas y duraciones ajustadas.

| Efecto | ID | Animación |
|---|---|---|
| Apertura/cierre | `nei_scale` | Apertura: escala `OutBack` 500 ms + opacidad `OutCubic` 200 ms · Cierre: `InCubic` 200 ms |
| Maximizar | `nei_maximize` | `OutCubic` 600 ms |
| Minimizar | `nei_squash` | Minimizar: `InCubic` 300 ms · Desminimizar: `OutExpo` 500 ms |
| Popups | `nei_fadingpopups` | `OutCubic` 200 ms |

Todos con `EnabledByDefault: false`: hay que activarlos explícitamente.

## Instalación

```sh
cp -r nei-animations/nei_* ~/.local/share/kwin/effects/
for id in nei_scale nei_maximize nei_squash nei_fadingpopups; do
  kwriteconfig6 --file kwinrc --group Plugins --key "${id}Enabled" --type bool true
  qdbus-qt6 org.kde.KWin /Effects org.kde.kwin.Effects.loadEffect "$id"
done
```

Para sustituir los integrados, desactiva también `scale`, `maximize`,
`squash` y `fadingpopups` en `kwinrc` (`<id>Enabled=false`) y descárgalos
con `unloadEffect`.

## Desarrollo

`build_nei_animations.py` regenera `nei-animations/` parcheando los
fuentes de Kinetic (clon en `/tmp/opencode/kinetic`); ajusta `SRC` si tu
clon está en otro sitio. Ver `informe-caelestial-kwin.md` para el análisis
de curvas (Plasma 6.8.4 vs. Caelestia vs. Kinetic) y las gráficas
`curvas-*.png`.
