# SimuPLC · Fase 3.8.1

En [LSFULL](https://pasir2025.github.io/LSFULL/), abre **Control → Preferencias → Tema de los editores**. Solo Control muestra el selector. Ladder y FBD adoptan automáticamente el tema elegido.

[Ver selector de temas](menu.png)

## Cruces sin conexión

| Antes | Ahora |
|---|---|
| ![El conductor vertical tapa el arco](antes.png) | ![Conductor vertical continuo](despues.png) |

El arco horizontal se dibuja por encima del vertical. La línea vertical queda continua y el cruce sigue sin nodo eléctrico.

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

## Bloques y respuesta táctil en FBD

La versión 04141e3 interpretaba la presencia de color de texto como indicador de tema oscuro. Ahora se consulta la clase del tema. Se compararon los estilos de los bloques de Original, LOGO y Plomo Pro con fbdc688.

Con 42 bloques y 21 conexiones en Chromium con pantalla móvil emulada, se midieron 30 toques en bloques y pines. La mediana desde el inicio del toque hasta la primera llamada a requestAnimationFrame tras el clic pasó de 15,35 ms a 15,75 ms. Esta medida no incluye la presentación física del cuadro. Falta verificar la demora en el teléfono afectado.

En Ladder se revisaron los cambios de la fase 3.8.1. Se mantuvo intacta la gestión de arrastre de textos y referencias.
