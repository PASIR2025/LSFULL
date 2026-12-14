# HMI 4.6 · Transporte de cajas

![Banda con tres sensores y caja en el primero](banda.png)

En Stop, suelta una caja sobre el centro de la banda. En las propiedades de la caja también puedes elegir **Banda de origen** y **Posición inicial del centro (%)**. Para separarla, elige **Posición libre** o arrástrala fuera. Las cajas fijadas mantienen su posición absoluta.

En la banda, asigna las señales de los tres sensores y ajusta sus posiciones. Por defecto se sitúan al 25 %, 50 % y 75 %. El porcentaje se mide desde el extremo izquierdo antes del giro. Invertir la marcha conserva la ubicación de los sensores.

Al pulsar Play, la banda mueve las cajas cuando su señal de motor está activa. El haz se ilumina en verde al detectar el cuerpo de una caja. La señal al control depende de la opción de contacto. Stop repone las cajas manuales y retira las generadas automáticamente.

Para verificar la alineación tras girar y cambiar el largo, ejecuta `python tools/tests/hmi-conveyor.py`.
