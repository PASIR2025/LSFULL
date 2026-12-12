# Cableado en Ladder y FBD

En [LSFULL](https://pasir2025.github.io/LSFULL/), detén la simulación y arrastra desde la parte central de un tramo.

- En Ladder, mueve un tramo vertical a izquierda o derecha. Al acercarlo al eje de otro tramo vertical, ambos se alinean. Los horizontales permanecen sujetos a sus terminales.
- En FBD, mueve un tramo horizontal arriba o abajo, o uno vertical a izquierda o derecha. Para quitar un desvío, vuelve a acercarlo al eje original. Las esquinas conservan sus controles de ajuste.
- Un arco indica un cruce sin unión entre cables independientes. Se dibuja cuando hay espacio a ambos lados del cruce y se omite cerca de las esquinas. El arco no modifica las conexiones.
- Un doble anillo azul y blanco indica el pin de partida en FBD. Un borde discontinuo identifica el cable seleccionado.

| Ladder | FBD | Pin en negro profundo |
|---|---|---|
| ![Tramos alineados](ladder-wire.png) | ![Selección y arco](fbd-wire.png) | ![Pin seleccionado](fbd-pin.png) |

Las capturas proceden de Chromium con pantalla táctil emulada de 390 × 844. Las pruebas de arrastre y recuperación se reproducen con `python tools/tests/segments.py`. Se usan los campos existentes `points` y `routeVersion` en Ladder y `bends` en FBD. Las conexiones virtuales mediante etiquetas de FBD conservan su comportamiento.
