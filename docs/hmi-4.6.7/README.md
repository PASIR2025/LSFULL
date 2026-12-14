# HMI 4.6.7 · Trasvase y motorreductores

![Dos bombas en paralelo](trasvase.png)

## Prueba de trasvase

1. En Stop, coloca dos tanques en proceso simulado. Asigna a A una capacidad de 1000 L con 100 % inicial y a B 2000 L con 0 %. Elige porcentaje y litros.
2. Asigna las mismas bombas a vaciado de A y entrada de B. La segunda conexión de cada lado crea una derivación en T automáticamente. También puedes repetir la conexión mediante Tuberías.
3. En cada bomba selecciona estrella–triángulo y configura principal, estrella y triángulo. El control puede ser también un motor del circuito de potencia. El simulador eléctrico determina la conexión efectiva.
4. En la demostración, pulsa Play, activa Principal y Estrella de P1. Desactiva Estrella antes de activar Triángulo. Los pulsadores son mantenidos. Repite con P2 o alterna las bombas. La secuencia automática y el corte por nivel bajo corresponden al programa de control.
5. Comprueba que con ambas bombas a 3000 L/min se transfieren 100 L/s en este modelo ideal. Al agotarse A, B contiene 1000 L, equivalentes al 50 %. La succión naranja advierte de marcha en seco y no desconecta el motor.

![Aspiración sin líquido](dry.png)

## Modelo de caudal

Cada bomba admite un origen y un destino. Una aspiración sin tanque representa alimentación ilimitada. Una descarga libre sale del sistema. Se admiten hasta dos bombas por lado y una válvula común de entrada y otra de salida por tanque. Las derivaciones son automáticas, sin tes independientes.

El caudal nominal se multiplica por la velocidad relativa y la apertura de las válvulas. Si no se asigna caudal se usa la velocidad de vaciado del origen o, en su ausencia, la de llenado del destino. La capacidad predeterminada es 1000 L. Las ramas comparten el volumen disponible al comienzo del paso de simulación. Al llenarse el destino, la transferencia se limita salvo que se permita desbordamiento. En ese caso el exceso se pierde. No se modelan presiones ni curvas hidráulicas.

## Motorreductor

![Motorreductor a la izquierda](reductor.png)

Selecciona la configuración mecánica del motor, su velocidad nominal y la relación. Vincula el motor a la banda y elige acoplamiento izquierdo, derecho o independiente. Deja espacio en el lienzo para el motor. Con 1800 rpm y reducción 1:10, el eje de salida gira a 180 rpm y la banda avanza al 10 % de la velocidad configurada a plena marcha. La relación conserva el sentido.

## Verificación

Ejecuta `node tools/tests/hmi-liquid.mjs` y `python tools/tests/hmi-plant.py` desde la raíz del proyecto. La segunda prueba utiliza Playwright y Chromium.
