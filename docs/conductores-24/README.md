# Control · Conductores en LSFULL

[Probar SimuPLC](https://pasir2025.github.io/LSFULL/) · Comparación con `4d5591d`

| Antes | Con iluminación |
|---|---|
| ![Simulación anterior](antes-simulacion.png) | ![Simulación actual](on.png) |

En el primer circuito, acciona S1. El tramo naranja cambia de atenuado a iluminado y se enciende H1. La fase del tercer circuito tiene color manual verde y trazo continuo. A la derecha, el PE permanece verde segmentado y sin halo.

| Tema | Edición | Simulación |
|---|---|---|
| Claro | [Ver](light.png) | [Ver](on-light.png) |
| Grafito | [Ver](graphite.png) | [Ver](on-graphite.png) |
| Oscuro | [Ver](deep.png) | [S1 abierto](sim.png) / [S1 cerrado](on.png) |

## Uso

1. En Control, junto a Preferencias, abre **Cable**. Elige un color industrial o **Más colores**. Todos los siguientes conductores ordinarios usarán esa elección hasta que la cambies o recargues el editor. Cada tramo conserva su color al guardar.
2. Para cambiar varios tramos existentes, vuelve a abrir **Cable**, activa **Pintar cables** y toca cada tramo. Puedes deshacer y rehacer. Usa **Salir del pincel** o Esc al terminar.
3. Para quitar un color manual, pinta con **Auto** o usa [las propiedades del tramo](selector.png). Auto usa las preferencias cuando las conexiones fijas identifican un único potencial. Los tramos ambiguos quedan neutros en edición. En simulación el motor determina el estado. Un L1 pintado de azul conserva su función eléctrica.
4. En [Preferencias](preferencias.png) puedes atenuar o apagar el halo y ocultar los colores personalizados sin borrarlos. El halo tiene dos trazos SVG reutilizados, sin animación ni desenfoque. La intensidad predeterminada es 65 %. En fondo claro se reduce el efecto para conservar contraste.

[Paleta de escritorio](paleta-pc.png) · [Móvil](paleta-movil.png) · [Tablet](paleta-tablet.png)

## Verificación

- Chromium con Playwright en 1366 × 768, 390 × 844 y 820 × 1180. Móvil y tablet emulados. Tres conductores consecutivos con el mismo color, excepción PE, pincel, Auto, deshacer y rehacer, halo al 20 % y 90 % y apagado.
- Cuatro ciclos de interruptor y cuatro de pulsador por tamaño. Importación de proyecto antiguo, nueve colores manuales, zoom, desplazamiento, movimiento de elemento en PC y persistencia. Sin cambios en bornes, trazado ni cálculo eléctrico.
- Prueba integrada de Control, Ladder, FBD y HMI con guardado, recuperación, exportación e importación en perfiles limpios. Datos comerciales simulados en almacenamiento local y de sesión, IndexedDB y caché. Comprobación de limpieza y solicitudes de compra o licencia.
- Muestras de impresión del dibujo de Control [en color](control-color.pdf) y [monocroma](control-mono.pdf). El PE mantiene el segmentado. El flujo PDF completo y PDF-01/02 quedan fuera del cambio.
- Se modificaron `control.html`, `tools/tests/control-conductors.py` y las evidencias de esta carpeta. Ladder y FBD conservan sus códigos de señal. Se recomienda mantenerlos separados de la paleta de Control.

## Rendimiento

Mediana en ms por redibujado de edición o actualización visual de simulación. Mediana de tres ejecuciones de 21 lotes alternados por versión, con lectura de estilo y geometría. La medición incluye trabajo del navegador en el hilo principal. La velocidad de presentación de fotogramas en equipos físicos queda por validar.

| Conductores | Operación | 4d5591d | Actual |
|---|---|---:|---:|
| 10 | Edición | 0,215 | 0,062 |
| 10 | Simulación | 0,085 | 0,082 |
| 109 | Edición | 2,200 | 1,113 |
| 109 | Simulación | 0,927 | 0,900 |

El ensayo repite el mismo circuito con colores manuales y PE. La mayor ganancia ocurre al reutilizar los trazos SVG que siguen en el mismo orden durante la edición. Al seleccionar un tramo o reemplazar un proyecto se pueden reconstruir los trazos. Los resultados no estiman el tiempo de carga inicial ni el coste de un cambio completo de topología.

Para reproducir, desde la raíz con Chromium, Python y Playwright instalados, ejecutar las pruebas funcionales y después la medición sin otras pruebas simultáneas.

```sh
python tools/tests/control-conductors.py
python tools/tests/lsfull-storage.py
python tools/tests/control-conductors.py --bench
```
