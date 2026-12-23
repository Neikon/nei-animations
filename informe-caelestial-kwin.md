# Traer las animaciones de Caelestia (Quickshell) a KDE Plasma como efecto de escritorio

Fecha: 2026-12-23. Investigación de viabilidad, sin prototipo construido todavía.

## Conclusión corta

Sí, pero solo la parte de **ventanas del compositor** (abrir, cerrar, minimizar,
maximizar, popups), no la UI del shell (barra, lanzador, notificaciones,
workspaces de Hyprland).

La ruta que cumple «instalar un efecto como los de la KDE Store» es un efecto
**JS** estilo Kinetic. La fidelidad de las curvas de Caelestia será aproximada:
KWin en JS solo acepta curvas nombradas de `QEasingCurve`, no Bézier
personalizado. Si se quiere la curva exacta, hace falta un efecto **C++**,
que sí puede construir `QEasingCurve::BezierSpline`, pero hay que compilarlo.

## Qué se puede y qué no se puede traer

| Parte de Caelestia | ¿Como efecto KWin? |
|---|---|
| Abrir/cerrar ventanas (`windowsIn`/`windowsOut` de Hyprland) | Sí: `effects.windowAdded` / `effects.windowClosed` + `animate()` |
| Minimizar/maximizar | Sí, mismo mecanismo que Kinetic (`kinetic_squash`, `kinetic_maximize`) |
| Popups / capas (`layerIn`/`layerOut`) | Parcial: popups de KWin (`kinetic_fadingpopups`), no capas de Hyprland |
| Barra, lanzador, notificaciones, OSD de Quickshell | No: es UI de Plasma/Quickshell, no del compositor |
| Cambio de workspace de Hyprland | No tal cual: en KWin es otro efecto (cambio de escritorio) |
| Colores/tokens Material 3 de Caelestia | Fuera de alcance: eso sería tema de Plasma, no efecto |

## Evidencia en el fuente actual de KWin

Clon de verificación: `/tmp/opencode/kwin-probe` (rama actual al investigar).

### JS: `animate()` solo acepta `QEasingCurve::Type` (un número)

- `src/scripting/scriptedeffect.cpp:92-98`: la forma objeto de `animate()`
  lee `curve` solo si `isNumber()` y la guarda como `QEasingCurve::Type`.
- `src/scripting/scriptedeffect.cpp:477-488`: la forma legacy
  `animate(window, ..., int curve, ...)` hace `qec.setType(...)` si
  `curve < QEasingCurve::Custom`, o `GaussianCurve` especial. Nada más.
- Consecuencia: pasar `QEasingCurve.BezierSpline` (45) desde JS solo
  selecciona el tipo, sin poder añadir segmentos con
  `addCubicBezierSegment()`. No hay API JS para puntos de control.

### C++: el motor sí soporta Bézier personalizado

- `src/effect/animationeffect.h:387`: `animate(..., const QEasingCurve &curve, ...)`.
- `src/effect/animationeffect.cpp:264`: `animation.timeLine.setEasingCurve(curve)`.
- `src/effect/timeline.cpp:195-198`: `TimeLine::setEasingCurve(const QEasingCurve &)`
  guarda el objeto completo.
- Por tanto un efecto C++ puede hacer `QEasingCurve(QEasingCurve::BezierSpline)`
  + `addCubicBezierSegment()` con los puntos exactos de Caelestia, incluidos
  los multi-segmento (p. ej. `emphasized`, 12 valores = 2 segmentos de 6).

### QML declarativo: descartado para esto

- `examples/quick-effect/package/contents/ui/main.qml` es un `SceneEffect`
  con `delegate` por pantalla: un takeover de pantalla completa por monitor,
  con `ScreenEdgeHandler`/`ShortcutHandler`. No hay gancho por ventana ni
  `animate()` en esa API. Sirve para overlays, no para abrir/cerrar ventanas.

## Las curvas de Caelestia y su mapeo a JS

Valores de `plugin/src/Caelestia/Config/tokens.hpp` (shell de Caelestia) y
`hypr/hyprland/animations.lua`:

- Duraciones: small 200, normal 400, large 600, extraLarge 1000;
  expressiveSpatial 350/500/650 (fast/default/slow);
  expressiveEffects 150/200/300.
- `emphasizedDecel` `{0.05, 0.7, 0.1, 1}` (apertura, `windowsIn`)
- `emphasizedAccel` `{0.3, 0, 0.8, 0.15}` (cierre, `windowsOut`)
- `standard` `{0.2, 0, 0, 1}` (movimiento)
- `expressive*Spatial` con `y > 1` (p. ej. `{0.42, 1.67, 0.21, 0.9}`):
  overshoot / rebote leve.
- `expressive*Effects` sin overshoot (`y ≈ 0.8–0.94`).

Mapeo aproximado a tipos nombrados de Qt (aproximación por forma, no medida
numéricamente; perderá parte del carácter «expressive»):

| Caelestia | JS (`QEasingCurve`) | Duración sugerida |
|---|---|---|
| emphasizedDecel (abrir) | `OutQuart` (alternativa: `OutCubic`, como Kinetic usa `OutExpo`) | 400 ms |
| emphasizedAccel (cerrar) | `InQuart` / `InCubic` | 200 ms |
| standard (mover) | `InOutCubic` | 400 ms |
| expressiveSpatial (overshoot) | `OutBack` | 500 ms |
| expressiveEffects | `OutCubic` / `OutQuart` | 200 ms |

`animationTime(ms)` respeta el ajuste global de velocidad de animación de
KWin, como ya hace Kinetic.

## Ruta recomendada

1. **Fase 1 — prototipo JS** (sin compilar, instalable con
   `kpackagetool6 --type KWin/Effect` y publicable en la KDE Store, igual que
   Kinetic): paquete `caelestial/` con `metadata.json`
   (`X-Plasma-API: javascript`) y `contents/code/main.js` con
   `windowAdded`/`windowClosed`, animando `Effect.Scale` + `Effect.Opacity`
   (y `Effect.Translation` si conviene) con las curvas/duraciones de la tabla.
   Verificar entonces los ganchos de minimizar/maximizar y si conviene
   `X-KWin-Exclusive-Category` como Kinetic.
2. **Fase 2 (solo si la fidelidad importa) — efecto C++**: mismo diseño, pero
   construyendo `QEasingCurve::BezierSpline` con los puntos exactos de
   `tokens.hpp`. Coste: compilar contra Qt/KF6 de la versión de Plasma, y
   distribuir binario o script de build. Ya no es «descargar y activar».

## Riesgos / lo no verificado

- El mapeo de curvas es cualitativo; habría que probarlo a ojo en Plasma real
  (no se ha instalado ni ejecutado ningún prototipo).

## Anexo: Plasma 6.8.4 por defecto vs. Caelestia vs. Kinetic (verificado en fuente)

Fuente: tag `v6.8.4` de KWin (`src/plugins/*/package/contents/code/main.js` y
`metadata.json`). Solo curvas nombradas de `QEasingCurve`; si un `animate()` no
declara `curve`, el valor por defecto es `Linear` (`scriptedeffect.cpp`).

| Efecto Plasma 6.8.4 | Activado por defecto | Apertura | Cierre / resto |
|---|---|---|---|
| `scale` | Sí (`toplevel-open-close-animation`) | `OutCubic`, 200 ms, escala 0.8 + opacidad | `InCubic`, 200 ms |
| `fade` | No | `Linear` implícito, 150 ms | `OutQuart`, 600 ms (150×4) |
| `maximize` (Stretch) | Sí | `OutCubic`, 250 ms | — |
| `squash` | Sí | Minimizar `InCubic`, 250 ms; desminimizar `OutCubic`, 250 ms | — |
| `fadingpopups` | Sí | `Linear`, 150 ms | `OutQuart`, 600 ms (150×4) |
| `fullscreen` | Sí | `OutCubic`, 250 ms | — |

RMSE frente a la curva Bézier de Caelestia (tiempo normalizado, 401 puntos;
menor = más parecido):

| Acción | Plasma 6.8 | Kinetic |
|---|---|---|
| Abrir (`emphasizedDecel`) | `OutCubic`: 0.1722 | `OutExpo`: **0.0496** |
| Cerrar (`emphasizedAccel`) | `InCubic`: **0.0246** | `Linear`: 0.2694 |
| Mover/maximizar (`standard`) | `OutCubic`: **0.0393** | `OutExpo`: 0.1573 |
| Popups (`expressiveDefaultEffects`) | `Linear` entrada: 0.2884 | `OutCubic`: **0.0211** |

Lectura: Plasma ya usa en cierre y movimiento la curva nombrada más cercana a
Caelestia; su punto débil es la apertura (demasiado «suave» frente a
`emphasizedDecel`) y los popups. Kinetic gana en apertura y popups, pero pierde
en cierre y movimiento. Un efecto JS «Caelestia» debería tomar `OutExpo` para
abrir, `InCubic` para cerrar, `OutCubic` para mover/maximizar y `OutCubic` para
popups — exactamente el mapeo numérico ya calculado. Gráfica:
`curvas-neianimations.png` (con la serie de NeiAnimations añadida).
- Comportamiento exacto con ventanas Wayland vs XWayland, y exclusividad con
  otros efectos de apertura/cierre, por verificar en la Fase 1.
- `emphasized` multi-segmento solo es reproducible en C++; en JS se pierde.

## Instalación verificada (2026-12-23)

Generado con `/tmp/opencode/build_caelestial.py` a partir de Kinetic y
instalado en `~/.local/share/kwin/effects/caelestial_*` (no en
`kwin/scripts/`: `scriptedeffect.cpp:177` busca
`kwin/effects/<id>/contents/code/main.js`).

Persistencia en `~/.config/kwinrc` `[Plugins]` (KWin abre `kwinrc`,
`main.cpp:86`): `caelestial_{scale,maximize,squash,fadingpopups}Enabled=true`
y `scale/maximize/squash/fadingpopupsEnabled=false`. Ojo: `kwriteconfig6`
sin `--file` escribe en `kdeglobals`, no en `kwinrc`.

Verificado en vivo (Wayland, Plasma 6.8.4): `isEffectLoaded` = `true` para
las 4 `caelestial_*` y `false` para los integrados; `node --check` OK en los
4 `main.js`; apertura y cierre de una ventana Kate real sin errores de JS en
el journal de `plasma-kwin_wayland`. La persistencia tras reinicio de KWin
no se ha probado reiniciando el compositor, pero depende solo de las claves
`[Plugins]` ya escritas y leídas con `kreadconfig6 --file kwinrc`.

Actualización (2026-12-23, tras reinicio): `systemctl --user restart
plasma-kwin_wayland` (nuevo PID 96516, 23:13:38) recargó automáticamente las
4 `caelestial_*` (`isEffectLoaded=true`) y dejó los integrados en `false`.
Antes del reinicio se ejercitaron maximizar/desmaximizar y
minimizar/desminimizar con un script de KWin (`setMaximize` + `minimized`)
y un popup con `notify-send`, sin errores de JS en el journal; una ventana
Kate abierta y cerrada tras el reinicio tampoco generó errores.

Renombrado completo (2026-12-23): los 4 efectos pasan de `caelestial_*` a
`nei_{scale,maximize,squash,fadingpopups}` (nombre visible
«NeiAnimations …»), sin cambiar curvas ni duraciones. Descargados en
caliente, instalados en `~/.local/share/kwin/effects/nei_*`, claves
`caelestial_*Enabled` eliminadas de `kwinrc` y `nei_*Enabled=true` escritas,
y recargados: `isEffectLoaded=true` para los 4 y `isEffectSupported=true`.
Paquete fuente: `nei-animations/` (generado por
`/tmp/opencode/build_caelestial.py`, renombrado en su salida).
