# SimuPLC 3.9.1 en LSFULL

Para crear una derivación, detén la simulación y toca un pin y después el conductor. En FBD empieza por una entrada libre de un bloque receptor. La nueva conexión reutiliza el pin de origen. Un cruce entre señales distintas no las une.

| FBD con I1, Q1, Q2 y Q3 | Ladder con ramal seleccionado |
|---|---|
| ![Dos nodos y un codo](fbd.png) | ![Desplazamiento vertical](ladder.png) |

Al arrastrar un tramo común, los ramales que lo comparten se ajustan juntos. En Ladder, al conectar un peldaño inferior a un borne de entrada ocupado en el superior, el recorrido gira cerca del borne. No se calcula una ruta global que evite todos los obstáculos.

En FBD mueve un bloque cerca de la altura de un pin de sentido opuesto o del eje central de otro bloque. La tolerancia es de siete píxeles en pantalla. La grilla empieza apagada en perfiles nuevos. Si una versión anterior guardó su estado activo, el botón de grilla permite apagarla. La captura FBD se tomó con grilla activa.

## Pruebas

- `tools/tests/segments.py` comprueba arrastre con ratón y toque emulado, nodos, selección, alineación de pines y columnas y recuperación de recorridos.
- `tools/tests/branch-performance.py` compara Chromium en perfiles móviles con el código de cb0752f. Cambia el recorrido de un conductor por cuadro y mide 30 intervalos tras 6 de calentamiento. Son milisegundos entre callbacks de animación, no latencia física de pantalla.

| Ancho | Conexiones | Mediana anterior | Mediana nueva | P95 anterior | P95 nuevo |
|---|---|---|---|---|---|
| 390 | 3 | 16,7 | 16,6 | 16,9 | 16,8 |
| 390 | 21 | 16,6 | 16,7 | 16,9 | 17 |
| 390 | 60 | 16,7 | 16,7 | 16,9 | 18,5 |
| 820 | 3 | 16,7 | 16,6 | 19,3 | 16,8 |
| 820 | 21 | 16,7 | 16,7 | 17,8 | 16,8 |
| 820 | 60 | 16,6 | 16,7 | 19,5 | 16,8 |
