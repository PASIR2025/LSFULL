# Control · Fase 3.7

En LSFULL, arrastra la rama perpendicular a la línea principal o su punto de unión. Un toque breve sigue permitiendo iniciar otra conexión. El deslizamiento requiere una T con tres tramos y dos de ellos alineados en sentidos opuestos. Se detiene antes del siguiente borne, esquina o nodo. Las uniones múltiples y los cruces visuales quedan fuera de este gesto.

[Antes](before-1366.png) · [Después](moved-1366.png)

La biblioteca permite colocar varios componentes consecutivos. Toca el fondo libre para cerrarla después de colocar el último. También se cierra al iniciar la simulación.

[Biblioteca en móvil](library-390.png) · [Preferencias en tablet](preferences-820.png)

## Colores

- **Neutro** es el valor inicial en perfiles nuevos. El PE conserva el verde y aparece segmentado por defecto.
- **Colores personalizados** muestra los colores de los tramos. Elegir un color en la paleta activa este modo desde Neutro.
- **Automático por potencial** sigue la correspondencia de polos de interruptores ITM, contactores trifásicos y relés térmicos trifásicos para orientar el dibujo. Los colores manuales tienen prioridad. Si varias fases pueden alimentar una salida, se evita asignarle una fase automáticamente.
- Los perfiles con la opción anterior de colores guardada como activa pasan a Automático. Con la opción desactivada se conserva el diseño neutro.
- La simulación usa el estado del motor eléctrico. En la prueba trifásica hubo tres conductores activos con el ITM abierto y seis al cerrarlo con el contactor abierto.

[Neutro](neutral-1366.png) · [Automático](auto-1366.png) · [ITM abierto](open-1366.png) · [ITM cerrado](closed-1366.png)

## Validación local

Chromium con ventanas de 1366 × 768, 390 × 844 y 820 × 1180. Las pruebas táctiles se emularon en escritorio. Para repetir los casos nuevos se ejecuta `python tools/tests/control-stage37.py` con Playwright y Chromium instalados.

Las pruebas cubren el deslizamiento en ambos ejes, deshacer y rehacer, conexión por toque, inserción consecutiva, preferencias antiguas, alimentación trifásica, arranque directo, inversión, estrella-triángulo y potenciales en conflicto.

Medianas en milisegundos por iteración de dibujo o simulación en Chromium local, 21 lotes por caso con el mismo circuito y colores manuales. Se usó la prueba de control-conductors.py con la base ajustada a 3c4dd27. Esta comparación mide el modo inicial y no estima los FPS en dispositivos físicos ni el coste del modo automático opcional.

| Conductores | Modo | 3c4dd27 | 3.7 |
|---|---|---:|---:|
| 10 | Edición | 0,063 | 0,061 |
| 10 | Simulación | 0,084 | 0,082 |
| 109 | Edición | 0,893 | 0,820 |
| 109 | Simulación | 0,853 | 0,860 |
