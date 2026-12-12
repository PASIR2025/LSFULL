# SimuPLC · Fase 3.8.1

En [LSFULL](https://pasir2025.github.io/LSFULL/), abre **Preferencias → Tema de los editores** desde Control. En Ladder y FBD toca el círculo de dos tonos junto al botón de biblioteca. El cambio se aplica a los tres editores. El diseño de HMI se conserva.

[Ver selector de temas](menu.png)

## Cruces sin conexión

| Antes | Ahora |
|---|---|
| ![Corte en el conductor vertical](antes.png) | ![Conductor vertical continuo](despues.png) |

El tramo horizontal conserva su arco. La línea vertical queda continua y el cruce sigue sin nodo eléctrico.

## Comparativa en PC

| Tema | Control | Ladder | FBD |
|---|---|---|---|
| Original | [![Control · Original](1366-Control-original.png)](1366-Control-original.png) | [![Ladder · Original](1366-Ladder-original.png)](1366-Ladder-original.png) | [![FBD · Original](1366-FBD-original.png)](1366-FBD-original.png) |
| LOGO | [![Control · LOGO](1366-Control-logosoft.png)](1366-Control-logosoft.png) | [![Ladder · LOGO](1366-Ladder-logosoft.png)](1366-Ladder-logosoft.png) | [![FBD · LOGO](1366-FBD-logosoft.png)](1366-FBD-logosoft.png) |
| Plomo Pro | [![Control · Plomo Pro](1366-Control-plomo.png)](1366-Control-plomo.png) | [![Ladder · Plomo Pro](1366-Ladder-plomo.png)](1366-Ladder-plomo.png) | [![FBD · Plomo Pro](1366-FBD-plomo.png)](1366-FBD-plomo.png) |
| Grafito industrial | [![Control · Grafito industrial](1366-Control-graphite.png)](1366-Control-graphite.png) | [![Ladder · Grafito industrial](1366-Ladder-graphite.png)](1366-Ladder-graphite.png) | [![FBD · Grafito industrial](1366-FBD-graphite.png)](1366-FBD-graphite.png) |
| Negro profundo | [![Control · Negro profundo](1366-Control-deep.png)](1366-Control-deep.png) | [![Ladder · Negro profundo](1366-Ladder-deep.png)](1366-Ladder-deep.png) | [![FBD · Negro profundo](1366-FBD-deep.png)](1366-FBD-deep.png) |

## Negro profundo en pantallas táctiles emuladas

| Pantalla | Control | Ladder | FBD |
|---|---|---|---|
| 390 × 844 | [Control](390-Control-deep.png) | [Ladder](390-Ladder-deep.png) | [FBD](390-FBD-deep.png) |
| 820 × 1180 | [Control](820-Control-deep.png) | [Ladder](820-Ladder-deep.png) | [FBD](820-FBD-deep.png) |

## Preferencias y compatibilidad

El tema se guarda en el perfil del navegador bajo `lsfull:simuplc_editor_theme_v1`. Al abrir por primera vez se utiliza el tema previamente guardado en Control. Si falta, se conserva el de FBD. Oscuro de FBD corresponde a Grafito industrial. En un perfil nuevo se utiliza Original. Las cuadrículas conservan sus dimensiones propias.

Se comprobaron las 45 combinaciones de tema, editor y pantalla en Chromium. Se compararon las conexiones antes y después de los cambios, la persistencia al recargar y el contenido HMI. También se probó el arranque de simulación en los tres editores en PC. Pruebas reproducibles en `tools/tests/editor-themes.py`, `tools/tests/control-visual.py` y `tools/tests/lsfull-storage.py`.

El error de sintaxis previo de `simuplc-save-choice-pdf-final` en index.html sigue pendiente. Las pruebas de representación de Control a color y monocroma no cubren la exportación PDF unificada.

## Rendimiento local de Control

Mediana de 21 lotes por caso del banco de pruebas de conductores en Chromium. Milisegundos por iteración con tema grafito. Las medidas no equivalen a FPS en teléfonos físicos.

| Conductores | Operación | fbdc688 | 3.8.1 |
|---|---|---:|---:|
| 10 | Dibujo | 0,059 | 0,055 |
| 10 | Simulación | 0,077 | 0,078 |
| 109 | Dibujo | 0,760 | 0,787 |
| 109 | Simulación | 0,820 | 0,840 |
