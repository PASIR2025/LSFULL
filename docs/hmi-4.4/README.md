# HMI 4.4 · Válvulas y tuberías

![Bomba en marcha con válvula de entrada abierta](llenado.png)

1. En Stop, selecciona un tanque vertical en **Proceso simulado · equipos**. Para usar una válvula proporcional selecciona tanque analógico en Pro.
2. Pulsa **Tuberías**. Une la salida naranja de la bomba con la entrada azul de la válvula. Une la salida de esta con la entrada superior del tanque. Si ya hay una bomba conectada directamente al tanque, basta unir la salida de una válvula libre a esa entrada para intercalarla.
3. Para vaciar, conecta la salida inferior del tanque a la entrada de otra válvula.
4. Arrastra un tramo para fijar un punto de paso. Toca el tubo y usa **Auto** para recuperar el trazado automático o **Desconectar** para quitarlo. Pulsa **Listo**.
5. Asigna los mandos a los equipos y pulsa Play. Mantén la bomba encendida y cierra la válvula de entrada. Sin descarga, el nivel se mantiene estable. Abre y comprueba que el flujo animado recorre ambos tubos.

El modelo didáctico multiplica la velocidad de llenado por la fracción de mando de la bomba y por la apertura de la válvula. Una válvula sola presupone una fuente con presión. Al quitar la última conexión de un lado vuelve a actuar el mando directo configurado para ese lado. El transmisor virtual comunica el nivel al control.

Cada tanque admite una bomba, una válvula de entrada y otra de salida. El trazado admite un punto manual por tramo y no evita obstáculos automáticamente. No se calculan presiones ni pérdidas de carga.

Pruebas con Chromium y Playwright en `tools/tests/hmi-vertical.py` y `tools/tests/hmi-electroniveles.py`.
