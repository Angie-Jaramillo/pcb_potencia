# Guía 2. Decisiones de diseño del puente H

Esta guía explica por qué la PCB del inversor es como es y qué conviene mejorar antes de repetirla. Los datos salen de los archivos KiCad del repositorio. Los pasos de diseño y fabricación están en la [Guía 1](01_Fabricar_PCB_4_capas.md).

**Las decisiones, en resumen:**

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué polígonos y no pistas? | La pista que pide la corriente es más ancha que el pad y no cabe entre los pines del TO-220 |
| ¿Por qué no una unión de tierras en estrella? | En conmutación rápida, un plano tiene mucha menos inductancia que varias ramas hacia un punto |
| ¿Por qué no se unen GND y GNDPWR? | El driver es aislado: ninguna corriente necesita cruzar de una tierra a la otra |
| ¿Por qué 4 capas? | Permiten planos completos de tierra y alimentación sin cortar el ruteo |
| ¿Por qué pads sin alivio térmico? | Los radios del alivio serían un cuello de botella para la corriente |
| ¿Qué se debe mejorar? | Tiempo muerto y desacople, sin montar los 100 nF de S1 y S2 (sección 6) |

> **Aviso.** Es un proyecto de estudiantes y puede tener errores. Quien use este material es responsable de verificar todo el proceso. El aviso completo está en el `README.md` y en `LICENSE.md`.

## 1. El circuito en un minuto

Cuatro MOSFET IRF540N forman el puente. Cada UCC21520 maneja una rama completa, y las dos señales de control encienden diagonales opuestas:

| Señal | Enciende | Salida |
|---|---|---|
| S1 | Q1 (alto, rama A) y Q4 (bajo, rama B) | OUT A a +60 V, OUT B a 0 V |
| S2 | Q3 (alto, rama B) y Q2 (bajo, rama A) | OUT B a +60 V, OUT A a 0 V |
| Las dos en alto | Ninguno: el driver lo bloquea | Todo apagado |

Los nodos de salida se llaman `ms1` (OUT A) y `ms4` (OUT B). Saltan entre 0 y 60 V en cada conmutación, y por eso son la principal fuente de ruido.

## 2. Polígonos en lugar de pistas

En esta placa **ninguna red de potencia usa pistas**. `+60V`, `GNDPWR`, `ms1` y `ms4` son zonas de cobre.

### 2.1 El problema: la pista es más ancha que el pad

La norma IPC-2221 relaciona la corriente con la sección del cobre ($A$ en mil²) y su calentamiento ($\Delta T$ en °C):

$$I = k \cdot \Delta T^{0.44} \cdot A^{0.725}$$

Con $k = 0.048$ en capas externas y $k = 0.024$ en internas, para 5 A resulta:

| Capa | Calentamiento de 10 °C | Calentamiento de 20 °C |
|---|---|---|
| Externa, 1 oz | 2,8 mm | 1,8 mm |
| Interna, 0,5 oz | 16,6 mm | 10,9 mm |

La clase POTENCIA usa 3 mm, pero el pad del TO-220 mide 1,9 mm de ancho y los pines están cada 2,54 mm:

![Comparación entre pista y polígono](figuras/pista_vs_poligono.svg)

*Figura 1. Tres formas de llegar al pin central de un TO-220, a escala.*

- **A. Pista de 3 mm.** Sobresale del pad y queda a 0,09 mm de los vecinos, que pueden estar a 60 V. El DRC la rechaza.
- **B. Pista de 1,97 mm.** Es la más ancha que respeta los 0,6 mm. Cabe, pero queda delgada en todo el recorrido.
- **C. Polígono.** Se estrecha solo en los milímetros donde pasa entre los pines, y luego se abre.

### 2.2 Qué más se gana

- **Menos calentamiento.** Un estrechamiento corto se enfría hacia el cobre ancho de los lados. Una pista larga y delgada no.
- **Contacto en todo el borde del pad.** La corriente entra por todos los lados disponibles.
- **Menos inductancia.** Un conductor ancho produce picos de tensión menores al conmutar.
- **Separación automática.** KiCad recorta la zona alrededor de cada pad ajeno.

![Polígonos reales de salida](figuras/poligonos_reales.png)

*Figura 2. Polígonos de `ms1` (arriba) y `ms4` (abajo) en las dos caras.*

El tramo más angosto de `ms1` y `ms4` fuera de los pads mide unos 3,7 mm. A 5 A se calentaría cerca de 6 °C según la misma fórmula.

> **Regla práctica.** Si la pista calculada es más ancha que el pad, use un polígono. Para señales y compuertas, use pistas.

### 2.3 ¿Por qué no hacer los polígonos enormes?

Los polígonos de `ms1` y `ms4` conmutan 60 V. Más área significa más acople capacitivo y más ruido. Deben ser tan anchos como pida la corriente, no más. Los de `+60V` y `GNDPWR` son estables y sí conviene que sean grandes.

## 3. Las tierras: un plano, no una estrella

La placa recibe tres alimentaciones (5 V, 12 V y 60 V) y tiene dos tierras: `GND` para la lógica y `GNDPWR` para la potencia.

![Esquema de tierras](figuras/tierras.svg)

*Figura 3. Los retornos de 12 V y 60 V comparten plano. La lógica queda aparte.*

### 3.1 Por qué GNDPWR no se une en estrella

Una recomendación común es llevar los retornos de potencia por caminos separados hasta un solo punto. Aquí se usó un plano continuo, por cuatro razones:

**1. La salida no tiene tierra.** La carga se conecta entre OUT A y OUT B, y las dos conmutan. Los retornos que llegan a `GNDPWR` son las fuentes de Q2 y Q4, los condensadores C3 y C4, los drivers y las fuentes de 12 V y 60 V.

**2. A esta velocidad manda la inductancia, no la resistencia.** Una rama de 30 mm sin plano debajo tiene cerca de 30 nH (1 nH por mm, valor aproximado). Al conmutar 5 A en 50 ns aparece:

$$V = L \cdot \frac{di}{dt} = 30\,nH \cdot \frac{5\,A}{50\,ns} = 3\,V$$

Son 3 V entre dos puntos que deberían estar a 0 V. El umbral del IRF540N es de 2 a 4 V, así que ese ruido en el lazo de compuerta puede encender un MOSFET que debía estar apagado. En un plano ancho, la inductancia es mucho menor.

**3. La estrella agranda el lazo de conmutación.** El pulso rápido debe ir del condensador del bus a los MOSFET y volver por el camino más corto. La estrella lo obliga a pasar por el punto común. Un lazo mayor produce más picos y más ruido.

**4. El driver necesita la misma referencia que el MOSFET.** VSSB debe estar al potencial de la fuente de Q2 y Q4. El plano los une con baja impedancia. Esa es también la razón para que las fuentes de 12 V y 60 V compartan `GNDPWR`.

> **¿Cuándo sí sirve la estrella?** En circuitos de baja frecuencia y señal pequeña, como audio o medición, donde importa la caída por resistencia. También es útil para cablear varios equipos a una fuente, fuera de la placa.

### 3.2 GND no se une a GNDPWR

- **No hace falta.** El UCC21520 pasa la señal por una barrera capacitiva interna. La unión sería necesaria con un driver sin aislamiento, como el IR2110.
- **Unirlas traería ruido.** Los pulsos de corriente del puente producen caídas de tensión en `GNDPWR`. Con una unión, parte de esa corriente podría circular por la tierra del microcontrolador.
- **Protege el control.** Si un MOSFET falla, los 60 V no tienen un camino directo hacia el microcontrolador o el computador.

La primera versión unía las tierras con 10 MΩ y 100 pF. La versión final eliminó ambos componentes.

> **El aislamiento se pierde fuera de la placa** si los 5 V salen de la misma fuente de 12 V, si las fuentes comparten el negativo o si el osciloscopio une las dos tierras. Para conservarlo, use una fuente independiente para la lógica.

### 3.3 La franja de 2 mm

Las **cuatro capas** quedan sin cobre en una franja de 2 mm bajo los drivers. Si una sola capa la cruzara, acoplaría ruido entre los dominios.

Es un aislamiento **funcional** para 60 V, no de seguridad. El integrado ofrece más de 8 mm de distancia superficial, pero la placa la reduce a 2 mm. No sirve para trabajar con la red eléctrica.

## 4. Las cuatro capas

![Las cuatro capas de cobre](figuras/capas.png)

*Figura 4. Uso de cada capa.*

| Capa | Lado lógico | Lado de potencia |
|---|---|---|
| F.Cu | `S2` y GND | Compuertas, salidas y GNDPWR |
| In1 (GND) | Plano GND | Plano GNDPWR, sin pistas |
| In2 (PWR) | Plano +5V | Planos +12V y +60V |
| B.Cu | `S1` y GND | Salidas, `g4`, bootstrap y GNDPWR |

- **In1 no tiene pistas.** Cada corriente encuentra su retorno justo debajo, a 0,21 mm de F.Cu. El lazo pequeño reduce el ruido.
- **Con 2 capas**, las pistas de compuerta cortarían los planos de potencia.
- **+60V solo va por In2, de 0,5 oz.** Es el punto más exigido. En su corte más perforado quedan unos 13 mm continuos, además de tramos menores a los lados. Según la tabla de la sección 2.1, a 5 A se calentaría entre 10 y 20 °C. **Por eso 5 A es el límite de la placa.**

### 4.1 Vías

| Red | Cantidad | Tamaño | Función |
|---|---|---|---|
| `ms1` | 3 | 1,5 / 1,0 mm | Pasan la corriente de salida de B.Cu a F.Cu |
| `GNDPWR` | 51 | 1,0 / 0,5 mm | Unen los tres planos de potencia |
| `GND` | 67 | 0,6 / 0,3 mm | Unen los planos de la lógica |

Las tres vías de `ms1` soportan juntas unos 7 A con 20 °C de calentamiento (cálculo IPC con 18 µm de metalizado). En `ms4`, el cambio de capa lo hace el pin de fuente de Q3, que es pasante.

### 4.2 Pads sin alivio térmico

El alivio térmico une el pad al plano con radios delgados para facilitar la soldadura. En potencia, esos radios concentran la corriente. Aquí todas las zonas tienen conexión sólida. El costo es que cuesta más soldar.

En una placa nueva puede usar alivio térmico en la lógica y conexión sólida solo en los MOSFET y las borneras.

### 4.3 Separaciones

| Entre | Distancia | Motivo |
|---|---|---|
| Redes de potencia y lado alto | 0,6 mm | IPC-2221B, 31 a 100 V, capa externa sin recubrimiento |
| Lógica y potencia | 1,5 mm | Margen contra picos de conmutación |
| Planos de lógica y potencia | 2,0 mm | Barrera de aislamiento |

El lado alto se trata como potencia aunque lleve poca corriente: `g1`, `g4` y VDDA suben hasta unos 72 V (60 V del bus más 12 V del bootstrap).

## 5. Drivers, MOSFET y componentes

### 5.1 MOSFET IRF540N

Soporta 100 V, lo que deja un 40 % de margen sobre 60 V para los picos. Su resistencia típica de catálogo es de 44 mΩ a 25 °C y puede casi duplicarse en caliente.

Con 5 A continuos, un MOSFET caliente disipa cerca de 2 W. Sin disipador son 62 °C/W, es decir, **más de 120 °C sobre el ambiente**. Alternando al 50 % es la mitad, sin contar la conmutación. **Para 5 A use disipador.**

Por eso los transistores están separados entre 13 y 15 mm: cada uno puede llevar el suyo.

> La aleta metálica es el **drenador**. Las de Q1 y Q3 están a +60 V, y las de Q2 y Q4 conmutan con la salida. Si comparten disipador, use aislante (mica o silicona) y buje en el tornillo.

### 5.2 Red de compuerta

- **10 Ω en serie** (R4, R6, R9, R10): limita el pico a 1,2 A y amortigua oscilaciones.
- **10 kΩ a la fuente** (R3, R7, R11, R12): mantiene apagado el MOSFET si el driver no tiene alimentación.
- **Retorno cercano.** La pista de `g4` pasa dentro del polígono de `ms4`, que es su propia referencia. Así el lazo es pequeño.

### 5.3 Bootstrap

El MOSFET alto necesita una compuerta 12 V por encima de la salida. C1 y C2 guardan esa energía y se recargan cuando conduce el MOSFET bajo.

**¿Por qué 47 µF, si para cargar la compuerta basta menos de 1 µF?** Porque a 60 Hz el MOSFET alto puede conducir 8,3 ms seguidos. Durante ese tiempo, el condensador alimenta el driver (hasta 2,5 mA) y la resistencia de 10 kΩ (1,2 mA):

$$\Delta V = \frac{I \cdot t}{C} = \frac{3.7\,mA \cdot 8.3\,ms}{47\,\mu F} \approx 0.65\,V$$

Con 1 µF se descargaría antes de terminar el semiciclo. Los 4,7 Ω en serie (R5 y R8) limitan el pico de la primera carga a unos 2,5 A.

### 5.4 Condensadores del bus

C3 y C4 (2,2 µF, 100 V, poliéster) están junto a cada rama. Entregan los pulsos rápidos de corriente que los cables de la fuente no alcanzan a dar. El poliéster tiene baja resistencia interna y no tiene polaridad.

## 6. Qué mejorar antes de repetir la placa

La placa funcionó desde el primer montaje. Estos puntos salieron al revisar los archivos y comparar con las hojas de datos. No impidieron que funcionara, pero reducen el margen cuando otros la armen con componentes distintos.

### 6.1 No montar los 100 nF de S1 y S2 (prioridad alta)

C5, C6, C9 y C10 figuran como **100 nF** en el esquemático y el BOM, pero **no se soldaron en la placa que se probó. No los monte.**

TI recomienda entre **10 y 100 pF**, con una resistencia en serie de 0 a 100 Ω. Con 100 nF, cada señal vería 200 nF. Para una salida de control de 50 Ω, la constante de tiempo sería:

$$\tau = 50\,\Omega \cdot 200\,nF = 10\,\mu s$$

Eso deforma o elimina pulsos con PWM de varios kHz. Si sus cables de control son largos y hay ruido, monte 100 pF en esas mismas huellas.

### 6.2 Tiempo muerto muy justo (prioridad alta)

R1 y R2 (10 kΩ) programan 100 ns, con una tolerancia de 80 a 120 ns:

$$t_{DT}\,[ns] = 10 \cdot R_{DT}\,[k\Omega]$$

El IRF540N tarda entre 75 y 95 ns en apagarse según el fabricante, y más con 10 Ω en la compuerta. Casi no hay margen contra un cortocircuito de rama.

**Solución:** cambie R1 y R2 por **47 kΩ** (unos 470 ns) y programe al menos 500 ns en el microcontrolador. No requiere cambiar la PCB. En una versión nueva, agregue hasta 1 nF en paralelo con cada resistencia, como pide TI.

### 6.3 Falta desacople de 12 V (prioridad alta)

Entre VDDB y VSSB no hay condensador en la placa principal. TI pide uno cerámico de unos 10 µF y otro de 100 nF junto al integrado. Revise si el módulo los trae. Si no, suéldelos por debajo entre los pines 11 y 9 de cada módulo. Conviene poner también 100 nF en paralelo con C1 y C2.

### 6.4 Falta un electrolítico en el bus (prioridad alta con carga inductiva)

La bobina devuelve energía al bus en cada cambio de polaridad. Con solo 4,4 µF, la tensión puede subir mucho si la fuente no absorbe corriente. Agregue al menos **470 µF, 100 V** cerca de J2. Para cargas grandes, calcúlelo con la energía de la bobina.

### 6.5 Detalles para la próxima versión

- **Huella del UCC21520:** quedó más grande que el módulo real. Mida la distancia entre filas (22,5 mm en la placa) y corríjala.
- **Borneras:** encajan bien, pero conviene una separación mayor entre bornes que 3,5 mm, por ejemplo 5,08 mm.
- **Pistas del bootstrap de U1:** están en 0,2 mm, mientras que las de U2 tienen 0,5 y 0,6 mm. Iguálelas a 0,6 mm.
- **Diodos:** use UF4007. El 1N4007 es lento para conmutar a varios kHz.
- **Protección:** agregue fusible en la entrada de 60 V y protección contra polaridad inversa.
- **Puntos de prueba:** agréguelos en las compuertas, las salidas y las tierras.
- **Regla antigua:** `Inversor.kicad_dru` todavía menciona R13 y C3 como unión de tierras. R13 ya no existe y C3 ahora es un condensador del bus. Borre esas excepciones.

## 7. Por qué funcionó a la primera

Un buen resultado inicial no depende de un solo truco. Estas decisiones redujeron los errores más comunes:

1. Las reglas de KiCad para 60 V están desde la primera versión ruteada, y el DRC terminó en cero.
2. La potencia va por polígonos y planos, no por pistas.
3. Un driver aislado separa el control del ruido del puente.
4. Hay un plano de tierra continuo bajo cada zona de la placa.
5. El driver bloquea la orden de encender las dos diagonales a la vez.
6. El circuito ya se había probado en protoboard.

**Para discutir en clase:**

1. ¿Qué ancho de pista haría falta para 10 A? ¿Cabría en un TO-220?
2. ¿Qué cambiaría en las tierras si el driver fuera un IR2110?
3. ¿Qué valor mínimo de C1 se necesita para conmutar a 20 kHz?

## Fuentes

- [Hoja de datos del UCC21520, Texas Instruments](https://www.ti.com/lit/ds/symlink/ucc21520.pdf)
- [Hoja de datos del IRF540N](https://www.logosfoundation.org/instrum_gwr/roro/Datasheets/IRF540N.pdf)
- IPC-2221B, *Generic Standard on Printed Board Design*
