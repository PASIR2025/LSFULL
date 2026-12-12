# Control 3.5 · Zoom y derivaciones

[Probar LSFULL](https://pasir2025.github.io/LSFULL/) · Base 1c993b6

## Tamaño de los nodos

La compensación anterior imponía un diámetro mínimo de 7,6 px. Ahora el dibujo del punto sigue la escala del circuito. La zona táctil invisible conserva al menos 24 px de diámetro. El anillo azul temporal identifica el punto elegido.

| Zoom | Diámetro anterior | Diámetro medido |
|---|---:|---:|
| [30 %](zoom-0.3.png) | 7,6 px | 2,7 px |
| [60 %](zoom-0.6.png) | 7,6 px | 5,4 px |
| [100 %](zoom-1.png) | 9 px | 9 px |
| 150 % | 13,5 px | 13,5 px |

## Prueba con cinco pilotos

1. Conecta X2 del primer piloto a X2 del quinto. Baja el tramo horizontal para dejar espacio.
2. Toca X2 del tercero y luego el tramo común bajo el piloto. Repite con el segundo y el cuarto.
3. Mueve el primer piloto y comprueba que las tres derivaciones conservan sus coordenadas.

[Resultado en escritorio](rail-1366.png) · [Móvil](rail-390.png) · [Tablet](rail-820.png) · [Primer piloto desplazado](moved.png)

![Cinco pilotos encendidos](simulation.png)

En un cruce o superposición ambigua, elige un tramo libre o un nodo visible. Tocar un origen y cancelar no divide el cable. Los puntos derivados de recorridos compartidos pasan a ser uniones guardadas al completar una conexión desde o hacia ellos. Los proyectos ya guardados conservan su estructura al abrirse.

Se reutilizan los extremos, las rutas y las uniones del formato existente. Para compartir un mismo tramo se exige que coincidan el origen, el recorrido y las características del conductor, sin longitudes físicas asignadas. Si se corta un conductor con longitud indicada, esta se reparte en proporción al dibujo. Es una estimación que conviene revisar si el esquema no está a escala. Al eliminar una derivación se vuelven a unir los tramos compatibles de los nodos automáticos de esta fase.

## Comprobaciones

- Chromium con ratón en 1366 × 768 y tacto emulado en 390 × 844 y 820 × 1180. Medición de nodos visuales y reales, selección al 30 %, tres cortes, siete cables, deshacer, rehacer y carga en perfil limpio. Los 10 m del conductor inicial se conservaron tras dividir y volver a unir los tramos.
- En escritorio se verificaron el movimiento del primer piloto, un cruce ambiguo sin unión y cinco pilotos encendidos con tres uniones reales de retorno.
- Regresiones de selección, puentes, edición, recuperación de proyectos combinados con HMI y aislamiento de almacenamiento.
- Reproducción con Playwright y Chromium desde la raíz mediante `python tools/tests/control-branches.py`. Las capturas se generan en `/tmp/zoom35`.

Los dispositivos móviles físicos y el trazado automático avanzado de LOGO! quedan pendientes. Esta entrega está limitada a LSFULL.
