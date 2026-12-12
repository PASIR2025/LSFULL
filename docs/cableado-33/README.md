# Control · Cableado 3.0 a 3.3

[Probar LSFULL](https://pasir2025.github.io/LSFULL/) · Base 20b3d5e

## Uso

Arrastra un elemento hasta ver la guía de sus bornes. Desplaza un tramo horizontal arriba o abajo, o uno vertical a los lados. Regresa al eje de los bornes para eliminar los codos sobrantes. En Preferencias puedes desactivar la alineación de componentes, la de cables y las guías por separado. La cuadrícula sigue siendo independiente.

| Prueba | Captura |
|---|---|
| Alineación vertical al cambiar el zoom | [PC](vertical-1366.png) |
| Cinco pulsadores con entradas comunes | [PC](align-pb_no-1366.png) |
| Cinco pilotos | [Móvil](align-pilot-390.png) |
| Mover un tramo de un común con derivaciones existentes | [PC](rail-1366.png) · [Tablet](rail-820.png) |

## Auditoría y cambios

- El ajuste anterior comparaba indistintamente centros y bornes con 12 unidades del lienzo. Ahora se comparan coordenadas de bornes, incluidas las rotaciones. El umbral se convierte desde 6 px con ratón o 9 y 12 px con entrada táctil, según el ancho.
- Antes se excluían del arrastre los tramos adyacentes a terminales fijos. El nuevo gesto toma el segmento más próximo y conserva ambos extremos eléctricos. Las esquinas se calculan desde el recorrido al inicio del gesto y se simplifican con la función existente. Los tramos alineados no se unen por proximidad.
- Se conservan los campos de proyecto existentes. Los extremos a y b identifican bornes o uniones. La edición de tramos cambia únicamente la geometría del recorrido. Abrir desde el gestor establece la base de deshacer del nuevo proyecto.
- Las uniones derivadas que muestra el editor pueden depender de vértices coincidentes en cables que comparten borne. Esta etapa respeta los nodos ya existentes. Quedan pendientes los arcos y nodos sólidos, la creación automática de derivaciones y las rutas optimizadas hacia LOGO!.

## Verificación

Pruebas en Chromium a 1366 × 768 con ratón y a 390 × 844 y 820 × 1180 con tacto emulado. Se compararon los extremos, colores y coordenadas de uniones antes y después de los movimientos. Se verificaron deshacer, rehacer, recarga de datos, ajuste vertical con zoom en PC y conexión por toques en móvil y tablet. Las filas horizontales parten de tramos rectos guardados. La prueba del común parte de una red que ya contiene derivaciones. No se han probado equipos móviles físicos.

Desde la raíz se puede ejecutar `python tools/tests/control-wiring.py`. Las capturas se generan en `/tmp/wiring33`. Se probaron también la regresión de conductores y el almacenamiento combinado con HMI. No se modificaron los motores, las compras o las licencias.
