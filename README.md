# Maka Maka — Traducción al castellano

Traducción no oficial al castellano de **Maka Maka** (摩訶摩訶, Super Famicom, Sigma 1992).

- Traducción al español: **Glutenkill**
- Versión: **beta 4**
- Traducida directamente desde la ROM japonesa.


| | |
|---|---|
| ![Título](capturas/01-titulo.png) | ![Nombre](capturas/02-nombre.png) |
| ![Diálogo](capturas/03-dialogo.png) | ![Equipo](capturas/04-equipo.png) |

## Cómo aplicar el parche

1. Consigue tu propia copia del juego japonés: `Maka Maka (Japan).sfc` (1 MB, sin cabecera).
2. Aplica `parche/Maka Maka ES beta4.ips` con Lunar IPS / Floating IPS.
3. La ROM resultante ocupa 2 MB (se amplía para el texto en castellano).

Este repositorio no incluye ninguna ROM del juego.

## Pendiente

- Partida completa de prueba (combates y pueblos posteriores).

## Cambios

Ver [CAMBIOS.md](CAMBIOS.md).

## Estructura

- `es/` — texto en castellano (guion `cNN.txt` y textos del sistema `sys_*.txt`).
- `parche/` — parche IPS.
- `tools/` — herramientas de compilación (guía en `tools/LEEME.md`).
