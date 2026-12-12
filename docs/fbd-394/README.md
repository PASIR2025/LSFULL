# FBD 3.9.4

| Cruce sin unión entre ramas de I1 | Etiqueta Q2/1 seleccionada |
|---|---|
| ![Arco sobre la línea vertical y dos nodos](cruce.png) | ![Selección ámbar durante una pulsación larga](seleccion.png) |

En [LSFULL](https://pasir2025.github.io/LSFULL/), con la simulación detenida, arrastra desde el cuerpo del bloque sin seleccionarlo previamente. Los pines siguen sirviendo para cablear. Los cruces interiores entre ramas independientes del mismo pin usan el mismo criterio de espacio para el arco que los de señales diferentes.

Al tocar una etiqueta se resalta en ámbar. Puedes mantenerla pulsada y arrastrarla. Para eliminar la conexión o volver a cable, selecciona la etiqueta y pulsa el lápiz de Editar.

Capturas de Chromium con pantalla táctil emulada de 390 × 844. La prueba `tools/tests/edit-tools.py` mantiene la etiqueta pulsada 850 ms antes del arrastre y verifica ambas acciones del menú.
