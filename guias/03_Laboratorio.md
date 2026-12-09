# Guía 3. Laboratorio: diseñar, armar y probar un inversor

Práctica por grupos de 3 personas para construir un inversor monofásico en puente H y medir su salida. Usa la placa, el código y las guías [1](01_Fabricar_PCB_4_capas.md) y [2](02_Decisiones_de_diseno.md) del repositorio.

**Al terminar, cada grupo podrá:**

- Pasar un circuito de potencia del esquemático a los archivos de fabricación.
- Justificar anchos de cobre, separaciones y manejo de tierras.
- Energizar una placa de potencia por etapas y con seguridad.
- Comparar la tensión de salida medida con la calculada.

> **Aviso.** Es un proyecto de estudiantes y puede tener errores. Quien use este material es responsable de verificar todo el proceso. El aviso completo está en el `README.md` y en `LICENSE.md`.

## 1. Plan de trabajo

| Sesión | Trabajo | Entregable |
|---|---|---|
| 1 | Esquemático | Esquemático con ERC revisado |
| 2 | Reglas y ubicación | Vista 3D de la placa |
| 3 | Ruteo | Informe del DRC en cero |
| 4 | Revisión cruzada y pedido | Gerbers y lista de chequeo |
| — | Fabricación y envío (reserve 4 o 5 semanas) | Control probado en protoboard |
| 5 | Soldadura y pruebas sin energía | Tabla de continuidad |
| 6 | Control y compuertas, sin bus | Medida del tiempo muerto |
| 7 | Bus hasta 24 V y medición con carga | Tablas e informe final |

Las sesiones están pensadas para 2 o 3 horas. **Si el tiempo es corto**, el docente puede pedir las placas antes del semestre y empezar en la sesión 5. Primero debe corregir la huella del UCC21520, que quedó más grande que el módulo real (Guía 1, «Antes de pedir esta placa»).

## 2. Materiales por grupo

| Elemento | Cantidad | Nota |
|---|---|---|
| PCB y componentes del BOM | 1 juego | No monte C5, C6, C9 ni C10 |
| Raspberry Pi Pico (RP2040) | 1 | Con una Pico 2, ajuste `RELOJ_SISTEMA` |
| Fuente de 12 V con límite de corriente | 1 | Drivers |
| Fuente de 0 a 30 V con límite de corriente | 1 | Bus |
| Osciloscopio de 2 canales | 1 | Puntas en ×10 |
| Multímetro de verdadero valor eficaz (true RMS) | 1 | |
| Resistencia de 47 Ω, 10 W | 1 | Carga |
| Inductor de 1 mH, 3 A | 1 | Filtro; valor de ejemplo |
| Condensador de película de 10 µF, 100 V | 1 | Filtro, sin polaridad |
| Electrolítico de 470 µF, 100 V | 1 | Externo, entre +60V y GNDPWR en J2 |
| Gafas de seguridad | 3 | Obligatorias desde la sesión 5 |

Con 1 mH y 10 µF, el filtro corta cerca de 1,6 kHz: deja pasar los 60 Hz y atenúa los 20 kHz.

## 3. Reglas de seguridad

1. **Los grupos trabajan hasta 24 V en el bus.** La prueba a 60 V es una demostración del docente.
2. Ajuste el límite de corriente **antes** de conectar cada fuente.
3. Nadie energiza solo ni cambia conexiones con el bus encendido.
4. Al apagar, espere a que el bus baje de 5 V y confírmelo con el multímetro. El electrolítico conserva la carga.
5. La pinza del osciloscopio va **solo a GNDPWR** en las sesiones 6 y 7. Nunca a OUT A ni a OUT B.
6. No mida S1 o S2 al mismo tiempo que las compuertas, porque las pinzas unirían las dos tierras.
7. Use el portátil con batería, sin cargador. Así no une las tierras a través de la red eléctrica.

## 4. Diseño (sesiones 1 a 4)

Siga los pasos 1 a 7 de la Guía 1. Cada grupo entrega, además, estos cálculos:

1. Ancho de cobre para la corriente de su diseño, en capa externa e interna, con IPC-2221.
2. Ancho máximo de pista que cabe en el pin central del MOSFET que eligió.
3. Separación mínima para su tensión de bus.

En la sesión 4, **dos grupos intercambian sus diseños** y revisan:

- [ ] El DRC termina en cero errores y sin conexiones pendientes.
- [ ] Ninguna pista ni zona cruza la barrera de aislamiento.
- [ ] La huella del UCC21520 coincide con el módulo medido.
- [ ] El orden de pines del MOSFET coincide con su hoja de datos.
- [ ] Las zonas de una misma red en capas distintas están unidas por vías o pads.
- [ ] La serigrafía indica tensión y polaridad en cada conector.
- [ ] Los Gerbers incluyen las cuatro capas de cobre.

## 5. Armado y pruebas sin energía (sesión 5)

Suelde en el orden del paso 9 de la Guía 1. Antes de conectar cualquier fuente, complete la tabla:

| Medida | Debe dar | Medido |
|---|---|---|
| +60V a GNDPWR | Sin corto (puede cargar el condensador) | |
| +12V a GNDPWR | Sin corto | |
| +5V a GND | Sin corto | |
| GND a GNDPWR | Sin continuidad | |
| OUT A a +60V y a GNDPWR | Sin corto (en modo diodo, un sentido marca cerca de 0,5 V) | |
| OUT B a +60V y a GNDPWR | Sin corto (en modo diodo, un sentido marca cerca de 0,5 V) | |
| Compuerta a fuente, cada MOSFET | Cerca de 10 kΩ | |

## 6. Control y compuertas (sesión 6, sin bus)

### 6.1 Cargar el código

El programa está en `firmware/Modulacion.c`. Compílelo con el Pico SDK o con la extensión *Raspberry Pi Pico* de VS Code, y copie `modulacion.uf2` a la Pico en modo BOOTSEL.

Genera SPWM bipolar: portadora de 20 kHz, senoidal de 60 Hz e índice inicial de 0,9. Desde el monitor serial se cambia así:

| Comando | Efecto | Rango |
|---|---|---|
| `f 60` | Frecuencia de la senoidal, en Hz | 1 a 200 |
| `m 0.9` | Índice de modulación | 0 a 0,95 |

> La SPWM arranca apenas se energiza la Pico. Conecte siempre el control antes que el bus.

### 6.2 Conectar

| Pico | Conector J4 |
|---|---|
| GPIO16 (pin 21) | S1 |
| GPIO17 (pin 22) | S2 |
| VBUS (pin 40) | +5V |
| GND (pin 23) | GND |

Si intercambia S1 y S2, la salida solo se invierte 180°.

### 6.3 Medir

Deje **J2 sin fuente** y conecte 12 V en J1, con límite de 200 mA. Como el bus está descargado, OUT A queda cerca de GNDPWR. Solo en esta condición se puede medir `g1` con una punta normal.

1. Envíe `m 0`. Las dos señales quedan al 50 %.
2. Ponga el canal 1 en `g1` y el canal 2 en `g2`, con las pinzas en GNDPWR.
3. Amplíe un flanco a 100 ns por división.
4. Mida el tiempo entre que una compuerta baja de 2 V y la otra sube de 2 V.
5. Repita en el otro flanco, y luego con `g4` y `g3`.

| Rama | Flanco 1 (ns) | Flanco 2 (ns) | Frecuencia (kHz) | Tensión de compuerta (V) |
|---|---|---|---|---|
| A (`g1`, `g2`) | | | | |
| B (`g4`, `g3`) | | | | |

El código no agrega tiempo muerto: lo pone el driver, 100 ns con R1 y R2 de 10 kΩ. En la compuerta se ve distinto por la resistencia de 10 Ω y la carga del MOSFET.

> **Punto de control.** Si las dos compuertas de una rama están por encima de 2 V al mismo tiempo, **no conecte el bus**. Aumente R1 y R2 (por ejemplo, 47 kΩ dan unos 470 ns) y mida de nuevo. El docente firma este paso antes de continuar.

## 7. Prueba de potencia (sesión 7)

### 7.1 Sin carga

Desconecte el filtro y la carga. Con el límite del bus en 200 mA, suba de 0 a 12 V despacio. La corriente debe ser de pocas decenas de mA y estable. Si la fuente entra en límite o un MOSFET se calienta, apague el bus y vuelva a la sección 6.3.

### 7.2 Con filtro y carga

Conecte OUT A → inductor → carga → OUT B, con el condensador en paralelo con la carga. Suba el límite del bus a 1 A.

Para ver la salida con puntas normales, ponga el canal 1 en un extremo de la carga, el canal 2 en el otro y las dos pinzas en GNDPWR. Use la función **CH1 − CH2**.

La tensión esperada es:

$$V_{pico} = m \cdot V_{bus}$$

$$V_{rms} = \frac{m \cdot V_{bus}}{\sqrt{2}}$$

**Con 24 V en el bus y 60 Hz:**

| Índice | Pico calculado (V) | RMS calculado (V) | RMS medido (V) | Error (%) |
|---|---|---|---|---|
| 0,3 | 7,2 | 5,1 | | |
| 0,5 | 12,0 | 8,5 | | |
| 0,7 | 16,8 | 11,9 | | |
| 0,9 | 21,6 | 15,3 | | |

**Con $m$ = 0,9:**

| Medida | Valor |
|---|---|
| Tensión y corriente del bus | |
| Potencia de entrada | |
| Potencia en la carga ($V_{rms}^2 / R$) | |
| Eficiencia | |
| Temperatura del MOSFET más caliente a los 5 minutos | |

La carga de 47 Ω disipa unos 5 W a 24 V. **No la use a 60 V**: serían 31 W.

## 8. Preguntas para el informe

1. ¿Por qué la salida medida es un poco menor que la calculada? Nombre al menos dos causas.
2. ¿Qué pasaría en la placa si el tiempo muerto fuera cero?
3. Explique por qué `GNDPWR` es un plano y no una unión en estrella.
4. ¿Qué camino recorre la corriente cuando conducen Q1 y Q4? Dibújelo sobre las capas de la placa.
5. ¿Qué cambiaría en el diseño para manejar 10 A?

## 9. Evaluación

| Criterio | Peso | Excelente | Aceptable | Insuficiente |
|---|---|---|---|---|
| Esquemático y reglas | 15 % | ERC explicado y reglas justificadas con cálculos | Reglas correctas sin justificar | Reglas por defecto |
| Diseño de la PCB | 30 % | DRC en cero, barrera respetada y potencia en polígonos | DRC en cero con detalles por mejorar | Errores de DRC o conexiones faltantes |
| Armado y seguridad | 15 % | Soldadura limpia y todas las pruebas previas | Retoques menores | Energiza sin hacer las pruebas |
| Mediciones | 20 % | Tablas completas y error explicado | Tablas completas sin análisis | Datos incompletos |
| Informe y preguntas | 20 % | Responde con cálculos y mediciones propias | Respuestas correctas sin sustento | Respuestas incompletas |

Si el docente entrega la placa ya fabricada, el 30 % de diseño se evalúa con un análisis de la PCB existente.
