# Control 3.6 · Recorridos hacia LOGO!

[Abrir LSFULL](https://pasir2025.github.io/LSFULL/) · [Proyecto de prueba](cinco-pulsadores-logo.json) · Base 09ce070

| Antes | Después |
|---|---|
| ![Recorridos exteriores](before.png) | ![Recorridos directos](after.png) |

La comparación usa las mismas posiciones de S1 a S5 y de I1 a I5. La ruta exterior anterior se elegía antes de comprobar si había paso entre los equipos. Las cinco conexiones pasan de 20 a 10 esquinas y de 3239,5 a 2150,5 unidades de dibujo en total. En este ejemplo se redujo el recorrido un 33,6 %. La longitud eléctrica indicada en las propiedades se conserva.

## Cómo probar

1. Importa el archivo JSON en Control, inicia la simulación y pulsa S1 a S5. Debe encenderse la entrada correspondiente mientras mantienes el pulsador presionado.
2. Detén la simulación y desplaza un tramo. Abre sus [propiedades](properties.png) y pulsa **Restablecer recorrido automático** para recalcular ese cable. Puedes deshacer el cambio.
3. Para probar la creación desde cero, conecta el borne 4 de un pulsador situado encima del PLC a una entrada libre. El orden de selección de los bornes puede invertirse.

![S3 e I3 activos](simulation.png)

En el archivo de ejemplo, las cinco entradas usan los recorridos automáticos. La alimentación se acomodó manualmente para mostrar una línea común. Se verificó la importación del archivo en un perfil limpio y la respuesta de I3.

## Alcance

- Se prueban recorridos rectos, después dos esquinas con distintas alturas y finalmente desvíos laterales si hay un [obstáculo](obstacle.png). Se consideran las posiciones de los símbolos, las coincidencias con otros tramos y los cruces. Para bornes laterales enfrentados se intercambian los ejes.
- Se calcula al conectar o al restablecer el tramo. Las rutas manuales guardadas no se recalculan al abrir el archivo. Se mantienen las reglas específicas de variadores, monitores de fase y puentes internos de un equipo.
- Si los bornes no están enfrentados o los recorridos evaluados quedan bloqueados, se conserva el trazado anterior como alternativa. En montajes densos puede hacer falta un ajuste manual. No se reordena automáticamente toda la instalación.

## Verificación

[Claro](light.png) · [Móvil](after-390.png) · [Tablet](after-820.png)

Chromium en 1366 × 768 y tamaños emulados de 390 × 844 y 820 × 1180. Se comprobó la activación individual de I1 a I5 y su liberación, la conexión inversa, bornes alineados, obstáculos, recuperación de una ruta manual, restablecimiento, deshacer y rehacer. La prueba de bornes laterales se hizo en escritorio. Se ejecutaron también regresiones de edición táctil, nodos, zoom, puentes, colores y almacenamiento combinado con HMI. Queda pendiente la validación en dispositivos físicos.

La prueba principal se ejecuta desde la raíz con `python tools/tests/control-routing.py`, Playwright y Chromium. La captura de referencia requiere tener el commit 09ce070 en el historial local.
