# SimuPLC · Conductores de Control

Fase 2.1 · LSFULL · Base `a31d34b`

## Comparación en grafito

Mismo proyecto y escala. En la versión nueva se asignaron nueve colores. El tercer tramo de entrada es verde continuo. A la derecha se ve el PE segmentado.

| Antes | Después |
| --- | --- |
| ![Antes](antes.png) | ![Después](graphite.png) |

| Claro | Negro profundo |
| --- | --- |
| ![Claro](light.png) | ![Negro](deep.png) |

## Simulación

En la primera rama, observa el tramo naranja bajo S1 y el piloto H1 al cerrar el interruptor. El PE mantiene sus segmentos y no recibe el resaltado de fase.

| S1 abierto | S1 cerrado |
| --- | --- |
| ![Tramo sin tensión](sim.png) | ![Tramo energizado](on.png) |

## Selección y preferencias

Abre Propiedades con un doble clic sobre el cable o selecciona el tramo y pulsa el engranaje. Elige el color y pulsa **Aplicar**. **Automático** quita la personalización del tramo. En Preferencias, **Mostrar colores personalizados de conductores** permite ocultar temporalmente las asignaciones sin borrarlas.

| Color por tramo | Preferencias |
| --- | --- |
| ![Propiedades](selector.png) | ![Preferencias](preferencias.png) |

[Celular, 390 × 844](movil.png) · [Tableta, 820 × 1180](tablet.png) · [PDF a color](control-color.pdf) · [PDF con conductores monocromos](control-mono.pdf)

## Alcance técnico

- Control ya usaba preferencias por fase, neutro, PE y polaridad. Ahora cada tramo admite `wireColor` opcional en hexadecimal. Los proyectos sin esa propiedad siguen en automático. El valor se conserva sin transformación al cambiar de tema. Las preferencias de Control siguen en su almacenamiento aislado.
- La clase eléctrica existente determina el estado. La presentación usa luminosidad, opacidad y ancho. Las señales de transmisores conservan su gradiente funcional. La identificación PE utiliza bornes de protección y conectividad fija, además del estado PE del motor. El color verde por sí solo no marca tierra. No se cambiaron cálculos eléctricos, bornes, trazados ni rutas.
- Los trazos y áreas de interacción se reutilizan mediante un WeakMap. No se añaden filtros por cable ni ciclos de animación. La preferencia de impresión se aplica a los conductores en la copia visual de Control. Las muestras PDF se generaron imprimiendo esa captura en Chromium, sin pasar por el flujo completo de cajetín. PDF-01 y PDF-02 de FBD siguen pendientes.
- Ladder distingue selección azul, energía roja y señal analógica turquesa. FBD diferencia señal digital activa, analógica y selección. Conservar esas prioridades y evaluar el contraste por separado antes de extender la personalización.
- El cambio de ejecución se concentra en control.html. El Service Worker existente solicita HTML primero a la red. No se modificaron cachés ni datos comerciales.

## Pruebas reproducibles

Desde la raíz, con Chromium y Playwright, ejecutar `python tools/tests/control-conductors.py`, `python tools/tests/control-conductors.py --bench` y `python tools/tests/lsfull-storage.py`.

Mediana de 11 bloques alternados por versión en Chromium de escritorio. Cada bloque repite 24 veces el circuito pequeño o 5 el complejo. Se mide el redibujado con lectura de estilos y geometría después del calentamiento, sin incluir la carga inicial ni la resolución eléctrica. Son tiempos locales, no una medición de FPS en equipos físicos.

| Conductores | Operación | Base, ms | Fase 2.1, ms |
| ---: | --- | ---: | ---: |
| 10 | Edición | 0,337 | 0,254 |
| 10 | Simulación | 0,167 | 0,096 |
| 109 | Edición | 3,860 | 3,120 |
| 109 | Simulación | 1,560 | 1,000 |

La prueba visual verificó la importación antigua, nueve colores, conmutación de selector y pulsador durante cuatro ciclos por dispositivo, PE, tema, preferencia neutra, zoom, desplazamiento y persistencia. En PC también se movió un componente y se deshizo el cambio. Se compararon las rutas antes y después de asignar colores.

El proyecto combinado conservó cuatro bloques FBD, tres conexiones FBD, cuatro elementos Ladder, tres cables Ladder, cuatro componentes Control, dos conductores Control y once elementos HMI. Se verificaron guardado, recuperación, exportación, importación en perfiles limpios, reinicio y aislamiento con 72 claves simuladas en cada almacén web.
