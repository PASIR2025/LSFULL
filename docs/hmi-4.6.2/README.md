# Motor en perspectiva y enlace a potencia

![M1 en estrella y M2 en triángulo con bomba en giro inverso](potencia.png)

En Stop, selecciona **Circuito de control** como fuente. En el motor o la bomba elige **Accionamiento → Motor del circuito de potencia** y asigna la referencia del motor. El selector muestra los motores del circuito eléctrico. El modo digital sigue disponible para mando por bobinas.

El enlace usa el estado de marcha, el sentido y la conexión calculados por el simulador eléctrico. Sin alimentación de potencia, el eje se detiene aunque haya una orden de marcha. Una referencia de potencia sin datos se mantiene detenida. En la bomba, selecciona el sentido de bombeo. El giro contrario se representa con caudal nulo como simplificación didáctica.

La marca amarilla del acoplamiento gira a una velocidad visual de referencia de una vuelta cada 320 ms. En estrella se muestra al 65 % de esa velocidad para distinguir los estados. Este recurso no modifica las RPM del modelo eléctrico ni la velocidad de transporte.

La prueba en Chromium con Playwright se ejecuta con `python tools/tests/hmi-power.py`.
