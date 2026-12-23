# NeiAnimations

Efectos de ventana para KWin (Plasma 6), autocontenidos: no dependen de
ningún otro proyecto. Cada efecto es un paquete KWin/Effect con
`contents/code/main.js` y `metadata.json`.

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

`nei-animations/` es la fuente de verdad: edita los `main.js` y
`metadata.json` directamente, verifica con `node --check` y copia de
nuevo a `~/.local/share/kwin/effects/` (sin paso de generación).

Ver `NOTICE.md` para el origen histórico y `informe-caelestial-kwin.md`
para el análisis de curvas (documento de investigación, no una
dependencia).
