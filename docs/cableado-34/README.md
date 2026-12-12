# SimuPLC · Control 3.4

[Probar en LSFULL](https://pasir2025.github.io/LSFULL/) · Base 4071141

## El neutro y los cinco pilotos

Se conectó el mismo borne N a X2 de cada piloto por separado. La versión anterior elegía solo el vértice compartido más lejano. En esta prueba aparecía un único punto. Ahora se muestran cuatro separaciones del tramo común y el último codo queda limpio.

![Neutro compartido](common-1366.png)

[Origen seleccionado](origin-1366.png) · [Cable de H3 seleccionado](selected-1366.png) · [H3 separado](separate-1366.png) · [Simulación](live-1366.png)

Al bajar el cable de H3 se retira el punto bajo H3 y aparece el de la nueva separación en la bajada vertical del neutro. Al realinear el recorrido se recuperan los cuatro puntos originales. Quitar H3 deja tres puntos y deshacer restaura cuatro.

## Selección

[Dispositivo](device-1366.png) · [Cable en móvil](selected-390.png) · [Nodo en tablet](origin-820.png)

- El borde segmentado identifica el cable completo. El color del conductor y el segmentado de PE permanecen independientes.
- Los componentes seleccionados muestran fondo y contorno azules. Se tiñen las imágenes de símbolos compatibles. Los controles internos de equipos complejos mantienen sus propias representaciones.
- Un anillo azul marca el origen. Al pasar sobre un destino o presionarlo, el indicador verde o rojo señala compatibilidad con las reglas de edición. No certifica la seguridad eléctrica del circuito.
- Al elegir una separación visual, el editor reutiliza el extremo eléctrico común y sigue su trayectoria al completar la conexión. El toque inicial no divide los conductores guardados. La reorganización de redes en nodos persistentes queda para la fase 3.5.

## Cruces

[Ver puente en grafito oscuro](bridge-1366.png). En Preferencias, **Puentes en cruces sin unión** permite volver al cruce directo. El arco se representa en el tramo horizontal. Los encuentros muy próximos a un extremo, una esquina u otro puente pueden conservar el cruce directo. Las coincidencias entre redes independientes no generan uniones eléctricas.

## Validación

Se ejecutaron las pruebas de selección y ramas en Chromium con escritorio de 1366 × 768 y tacto emulado de 390 × 844 y 820 × 1180. Se usaron pilotos, pulsadores, un nodo explícito, PE y dos conductores independientes. Se comprobó la conservación de datos al cambiar la preferencia de puentes, la selección de un origen, el deshacer y la recuperación desde los datos guardados. El arrastre del cable de H3 se verificó en escritorio.

También pasaron las regresiones de cableado, colores, almacenamiento aislado y recuperación de proyectos combinados con HMI en perfiles limpios. Las pruebas de impresión corresponden a la captura de Control. No se intervino en el módulo PDF general.

Una medición local de referencia con 109 cables dio 0,880 ms antes y 0,947 ms después por redibujado, y 0,880 ms antes y 0,853 ms después por actualización visual de simulación. La prueba mide operaciones repetidas en Chromium, sin estimar fotogramas por segundo en equipos físicos ni el coste de redes densas con muchos cruces.

Para reproducir la prueba principal desde la raíz se puede ejecutar `python tools/tests/control-visual.py` con Playwright y Chromium instalados. Las capturas se generan en `/tmp/visual34`.
