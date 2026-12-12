# Control · Selección y pintado en LSFULL

[PC](area-1366.png) · [Móvil](area-390.png) · [Tablet](area-820.png)

En las capturas hay tres objetos seleccionados. El marco incluye un interruptor, un piloto y el conductor entre ambos.

## Pintar

Selecciona uno o varios cables y elige un color en **Cable**. La elección también queda disponible para los siguientes trazos. **Auto** retira el color manual. El PE conserva su identificación. **Pintar cables** permite continuar por otros tramos. Arrastra el fondo para desplazarte y toca brevemente una zona libre para salir. También puedes tocar un componente, pulsar Escape o iniciar Play.

El halo se inicia al 50 % en perfiles nuevos. Se respeta la intensidad guardada anteriormente.

## Organizar el circuito

1. Pulsa **▦** y elige **Seleccionar por área** o **Seleccionar uno a uno**. El marco incluye los componentes que toca y los cables cuyo recorrido completo queda dentro. Un segundo toque en el modo individual quita el objeto.
2. Arrastra un componente seleccionado para mover el conjunto temporal. **Eliminar** borra la selección y las conexiones de los componentes eliminados. Puedes deshacer la operación.
3. **Agrupar** guarda la relación entre componentes. El cableado interno acompaña al conjunto según sus conexiones. Los nodos compartidos con elementos externos se mantienen fijos. Los cables sueltos se pueden pintar y eliminar en conjunto. La agrupación permanente requiere dos o más componentes.
4. Selecciona un componente del grupo y vuelve a pulsar **▦** para **Bloquear posición**. El bloqueo protege los componentes contra desplazamientos, rotación y borrado. Se puede seguir cableando y operando en Play. Para separar un grupo bloqueado, primero desbloquéalo.

## Verificación

El proyecto conserva su versión. Los campos opcionales `layoutGroup` y `positionLocked` se guardan en cada componente. Los proyectos sin estos campos se abren sin grupos ni bloqueos.

La prueba `python tools/tests/control-stage38.py` usa Chromium con Playwright, ratón en 1366 × 768 y gestos táctiles emulados en 390 × 844 y 820 × 1180. Cubre pintado directo, Auto, pintado múltiple, salida del pincel, selección temporal, recuperación tras recargar, desplazamiento, conectividad, bloqueo, simulación, eliminación y deshacer/rehacer.

Comparación local con 4134642 mediante el banco de pruebas de control-conductors.py ajustado a esa base. Medianas de 21 lotes en ms por iteración, sin selección activa. No equivalen a FPS en hardware móvil.

| Cables | Operación | 3.7 | 3.8 |
|---|---|---:|---:|
| 10 | Edición | 0,061 | 0,057 |
| 10 | Simulación | 0,082 | 0,083 |
| 109 | Edición | 0,833 | 0,787 |
| 109 | Simulación | 0,860 | 0,893 |

## Vista integrada

Se comprobó que el botón Agrupar se puede pulsar desde la aplicación completa con la opción comercial visible en [PC](full-1366.png), [móvil](full-390.png) y [tablet](full-820.png).
