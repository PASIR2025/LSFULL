# HMI 4.5 · Bomba con variador

![Bomba a 60 Hz con válvula proporcional y tanque](variador.png)

En Stop, inserta **Bomba variable** (Pro). Selecciona la consigna analógica y su escala. Elige 50 o 60 Hz como frecuencia máxima. Si asignas una marcha digital, la bomba necesita esa señal activa. Sin marcha asignada basta la consigna.

En **Tuberías**, toca el pin naranja de la brida superior y el azul del tanque analógico en proceso simulado o de la válvula de entrada. La aspiración se considera alimentada. El modelo escala el caudal linealmente según el porcentaje de velocidad y la apertura de la válvula. La frecuencia indicada es simulada.

Con 60 Hz y una consigna del 50 %, comprueba 30 Hz en el visor. Al cerrar la válvula el motor sigue girando y se interrumpe el llenado.
