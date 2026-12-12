# Edición en FBD y Ladder · LSFULL 3.9.3

En [LSFULL](https://pasir2025.github.io/LSFULL/), detén la simulación para editar. Los botones ↶ y ↷ actúan sobre el editor visible. También puedes usar Ctrl+Z, Ctrl+Y o Ctrl+Mayús+Z. En macOS puedes usar ⌘ en lugar de Ctrl.

Cada editor conserva hasta 60 estados en memoria durante la sesión. Al cargar un proyecto se inicia un historial nuevo. Hacer una edición después de deshacer elimina la rama de rehacer. Los gestos de desplazamiento de pantalla y zoom no forman parte del historial.

## Etiquetas FBD

Selecciona un cable y usa Editar para convertirlo en etiquetas. La emisora se ubica arriba y a la derecha si hay espacio. La receptora se sitúa junto a la entrada. Al mover una etiqueta cambia su posición respecto al bloque. Si luego desplazas el bloque, la etiqueta conserva esa distancia. Los puntos sólidos indican derivaciones de la misma salida.

| Original | Negro profundo |
|---|---|
| ![Etiquetas en Original](claro.png) | ![Etiquetas en Negro profundo](oscuro.png) |

## Selección y grupos en FBD

- Abre el botón de cuadro discontinuo junto a la papelera. Para seleccionar por área arrastra un recuadro que contenga los bloques completos.
- Para seleccionar uno por uno toca los bloques y termina tocando el fondo. También puedes elegir Seleccionar todo.
- Arrastra un bloque seleccionado para mover el conjunto. Usa Agrupar para conservarlo en el proyecto y Desagrupar para separarlo.
- Bloquear posición impide mover la selección. Los pines siguen disponibles. Desbloquear posición permite volver a arrastrarla.
- Eliminar selección quita los bloques seleccionados y sus conexiones. Deshacer los recupera.

Los grupos y bloqueos se guardan como propiedades opcionales de los bloques. Los proyectos sin ellas se abren con los bloques independientes y desbloqueados. Las etiquetas preexistentes conservan su posición guardada.

## Verificación

Las pruebas en Chromium se ejecutan con `python tools/tests/edit-tools.py` en local y con `python tools/tests/edit-tools.py --live` en GitHub Pages. Se usan perfiles temporales sin acceso a servicios de compra. Las medidas de pantalla son 1366 × 768, 390 × 844 y 820 × 1180. Las dos últimas emplean entrada táctil emulada.
