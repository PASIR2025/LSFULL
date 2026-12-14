# HMI 4.3 · Tanque vertical

En HMI Pro, abre **Procesos industriales → Tanque vertical** y toca la superficie para colocarlo. Arrastra el equipo para moverlo y usa las esquinas para cambiar sus dimensiones. El SVG mantiene sus proporciones. En Propiedades, cambia nombre, color y porcentaje.

1. **Vinculado**. Asigna AI1, mínimo 10 y máximo 90. Con valores de 10, 50 y 90 verás 0 %, 50 % y 100 %. Los valores externos se limitan visualmente al intervalo.
2. **Proceso simulado**. Usa un rango de 0 a 100 y valor inicial 50. Asigna Q1 al llenado y Q2 al vaciado, con velocidades de 20 y 12 unidades por segundo. También puedes usar un mando analógico con su escala correspondiente. Pulsa Play y conmuta las salidas del programa. Con ambas salidas digitales activas el nivel sube 8 puntos por segundo.
3. Para probar sensores sin hardware, reserva I1 e I2 en FBD. Configura alturas del 25 % y 85 % y contactos normalmente abiertos. Cada entrada se activa al alcanzar o superar su altura. Usa etiquetas distintas para cada sensor de la planta, también después de duplicar. Deja los campos vacíos para omitirlos. Las entradas quedan inhibidas en modo físico o con E/S externa conectada.
4. Detén la simulación, guarda el proyecto, vuelve a abrirlo y revisa las propiedades.

La variante conserva el tipo analog-tank con vessel vertical. El nivel simulado es interno y no escribe en AI. Los equipos previos conservan sus rutas de funcionamiento. El módulo hmi-processes-v430.js contiene la configuración y la vista. La integración usa el reloj, las escalas y el cálculo de contactos existentes en index.html.

[Escritorio](escritorio.png) · [Vista móvil en Chromium](movil.png)

## Verificación

Ejecutar desde la raíz con Chromium y Playwright disponibles.

- python3 tools/tests/hmi-vertical.py pasó en Chromium. La prueba inyecta valores analógicos, mandos y tiempo de ciclo controlado, comprueba entradas FBD, simula una conexión externa y verifica la recuperación del proyecto HMI. Permite únicamente el error conocido de document.write.
- run-all.sh se detuvo en static-checks.mjs. Al ejecutar cada prueba del script y las cuatro anteriores de HMI individualmente, pasaron analog-catalog.mjs, fbd-simulation-engine.mjs y ladder-auto-junctions.py. Fallaron 17 de 20.
- El análisis estático y 13 pruebas de navegador registraron un error de sintaxis en el bloque de document.write que ya existe en 8b0bfe7. El control PWA señala que falta hmi.html. analog-library-visual.py y fbd-analog-mobile.py agotaron el tiempo de espera. No se ha aislado la causa de todos los fallos.
- Pendiente de validación en Android real, con un programa Ladder y con hardware físico.

## Prueba de conexiones de líquido

[Probar en LSFULL](https://pasir2025.github.io/LSFULL/hmi43.html) · [Ejemplo conectado](conexiones.png)

Coloca primero una bomba y las válvulas que necesites. Pon el tanque vertical en Proceso simulado. En Conexiones de líquido selecciona los equipos por nombre y señal. Las líneas se trazan automáticamente. Para desconectar, selecciona Sin conectar. Al quitar todas las conexiones de un lado se recupera el mando directo guardado.

La bomba representa una fuente con suministro disponible. Si solo hay una válvula de entrada, se presupone alimentación aguas arriba. El caudal de entrada es la velocidad configurada multiplicada por el mando de bomba y la apertura de válvula. La descarga es independiente. Un equipo eliminado bloquea su ruta hasta que se reasigne. Las líneas indican mando de flujo, incluso en los límites de nivel.

Esta primera versión usa una ruta de entrada y otra de salida por tanque. No reparte caudal entre depósitos ni calcula presiones. La neumática necesitará puertos propios para alimentación, trabajo y escape, y un modelo de válvula direccional. No se deben interpretar estas líneas como mangueras neumáticas.

## Editor 4.3.2 · Rama de desarrollo y laboratorio

En Stop arrastra el cuerpo del equipo para moverlo. En móvil, un toque abre Propiedades. Activa Fijar posición y tamaño para inmovilizarlo y desactívalo para volver a editar. El único marco de selección cambia a ámbar cuando está fijo. Las copias nacen desbloqueadas. Tamaño rápido → Estándar recupera la escala inicial de cada familia.

La biblioteca ofrece un solo Tanque vertical. El modo Digital usa las entradas y salidas discretas, el límite de dos tanques de Free y una escala de 0 a 100 %. En Pro se puede elegir Analógico y luego Vinculado o Proceso simulado. Los proyectos anteriores mantienen sus tanques originales.

En Conexiones de líquido selecciona una bomba de entrada entre las que ya colocaste. Cada tanque acepta una bomba a la vez. Para una segunda bomba independiente usa un segundo tanque. El modo Vinculado sigue una señal externa y oculta estas conexiones.

## 4.3.3 · Conexiones y electroniveles

[Ver el tanque con sensores internos y conexiones](electroniveles.png)

Selecciona el tanque y abre Conexiones de líquido. En Analógico puedes combinar una bomba convencional o con variador, una válvula de entrada y una de descarga. Seleccionar un equipo activa Proceso simulado. Para volver a seguir una variable externa, selecciona Vinculado en Origen del nivel. El transmisor opcional devuelve el nivel en unidades de ingeniería a una entrada AI del simulador local.

En Electroniveles internos escribe una entrada libre en Bajo y otra en Alto. Configura las alturas en porcentaje y los contactos NO o NC. El punto verde indica líquido a la altura del sensor y el dígito indica el estado lógico calculado. Para un contacto NC el punto verde coincide con un 0. En modo físico o con E/S conectada las señales simuladas no se envían al hardware.

Al abrir proyectos clásicos se convierten los tanques en memoria. Las señales originales se conservan como mandos directos si no hay un único equipo compatible. Guarda una copia para conservar la conversión sin cambiar el archivo original.

## 4.3.4 · Selección de electroniveles por fuente

En Stop selecciona la fuente y el tanque. En Electroniveles internos usa Elegir junto a Nivel bajo y Nivel alto o escribe la etiqueta exacta del elemento. La lista muestra entradas FBD, direcciones I de Ladder o contactos accionables de Circuito de control. Las etiquetas escritas se guardan en mayúsculas. Si eliges la entrada del otro nivel se intercambian al confirmar. El campo vacío desasigna el sensor.

[Ejemplo con SQ1 y FC](entradas-control.png)

La asignación pertenece al tanque y se conserva al cambiar de fuente. El nuevo editor debe tener las entradas correspondientes. Evita compartir direcciones con pulsadores. La prueba tools/tests/hmi-electroniveles.py usa los tres editores en Chromium y comprueba el guardado y la recuperación del proyecto completo.
