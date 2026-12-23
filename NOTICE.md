# Aviso de atribución

Los efectos `nei_*` de este repositorio son código independiente y
autocontenido: no requieren ni Kinetic, ni Caelestia, ni ningún otro
proyecto para instalarse o desarrollarse.

Origen histórico (no es una dependencia):

- Los `main.js` se derivaron de los efectos JS de KWin (KDE Plasma),
  difundidos por el proyecto `kwin-effects-kinetic`. Conservan sus
  cabeceras SPDX (`GPL-2.0-or-later`) y autoría original.
- Las curvas y duraciones se eligieron comparando numéricamente
  (RMSE) las curvas Bézier de Caelestia/Hyprland con las curvas
  nombradas de `QEasingCurve`; no se incluye código de Caelestia ni de
  Hyprland en este repositorio. Ver `informe-caelestial-kwin.md`
  (documento de investigación histórico).

Las modificaciones propias de NeiAnimations son: nombres/IDs, curvas,
duraciones y la corrección del typo `snappyness` → `snappiness` en
`nei_maximize`.
