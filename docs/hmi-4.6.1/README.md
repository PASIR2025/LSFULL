# HMI 4.6.1 · Accionamientos

![Motores y banda](mot.png)

En Stop, inserta **Motor** o **Bomba**. En Accionamiento puedes alternar entre Digital y Variador de frecuencia (Pro). Se guardan las asignaciones de cada modo. Los tipos de archivo anteriores siguen siendo válidos.

- **Marcha directa** usa una señal digital.
- **Inversión de giro** usa dos señales. Si ambas están activas, el simulador indica fallo y para el motor.
- **Estrella–triángulo** necesita el principal y una sola de las dos señales Y o Δ. El programa de control decide cuándo conmutar. El modelo muestra el estado lógico y no simula las curvas de par ni la inercia.
- **Variador** usa una salida analógica y su escala, con marcha digital opcional. En el motor se puede asignar también la reversa. La frecuencia máxima puede ser de 50 o 60 Hz.

En la banda elige un motor o conserva el mando directo. La dirección de montaje se combina con el sentido del motor. El porcentaje de velocidad se aplica al transporte de las cajas. Longitud y ancho se editan por separado en unidades del lienzo. El arrastre de las esquinas conserva las proporciones.

![Bomba de vaciado y válvula en serie](drain.png)

El tanque en proceso simulado admite **Bomba de vaciado** en Conexiones de líquido. También puedes unir el pin inferior del tanque a la aspiración de la bomba. Para intercalar una válvula, conecta tanque → válvula → bomba. La descarga es proporcional a la apertura y velocidad. Una bomba con variador requiere tanque analógico. Si no hay válvula, la bomba controla la descarga por sí sola.

Pruebas en Chromium con Playwright desde la raíz del proyecto mediante `python tools/tests/hmi-drives.py`, `python tools/tests/hmi-conveyor.py`, `python tools/tests/hmi-vertical.py` y `python tools/tests/hmi-electroniveles.py`.
