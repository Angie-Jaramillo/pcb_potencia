# Guía 2. Por qué la placa del inversor es así

Esta guía explica, en palabras simples, las decisiones de diseño de la placa del inversor. Para cada una dice qué es, qué se hizo y por qué. Los cálculos van aparte, en recuadros, para quien los quiera.

Si alguna palabra no le suena (pad, pista, zona, capa), está en el vocabulario de la [Guía 1](01_Fabricar_PCB_4_capas.md).

> **Aviso.** Es un proyecto de estudiantes y puede tener errores. Quien use este material es responsable de verificar todo el proceso. El aviso completo está en el `README.md` y en `LICENSE.md`.

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué zonas de cobre y no pistas? | Una pista con el ancho necesario no cabe entre las patas del transistor |
| ¿Por qué hay dos tierras? | Para que el ruido de la potencia no llegue al control |
| ¿Por qué 4 capas? | Las capas de adentro quedan libres para tierras y alimentación |
| ¿Por qué los pads van pegados sin «puentes»? | Para que pase toda la corriente |
| ¿Qué se puede mejorar? | Lo que dice la sección 6 |

## 1. Cómo funciona el circuito

Un **inversor** convierte corriente continua (la de una fuente o batería) en corriente alterna. Este usa un **puente H**: cuatro transistores (Q1 a Q4) que funcionan como interruptores.

- Cuando conducen **Q1 y Q4**, la corriente pasa por la carga en un sentido.
- Cuando conducen **Q3 y Q2**, pasa en el sentido contrario.
- Al alternar muy rápido entre los dos estados, la salida se vuelve alterna.

Los transistores no se pueden manejar directo desde un microcontrolador. Para eso están los **drivers** (U1 y U2, UCC21520): reciben las señales S1 y S2 del control y encienden los transistores.

> **Peligro que el diseño evita:** si los dos transistores de un mismo lado (Q1 y Q2, o Q3 y Q4) conducen a la vez, hacen un cortocircuito en la fuente. El driver lo impide: si recibe las dos señales al tiempo, apaga todo.

Las salidas se llaman `ms1` (OUT A) y `ms4` (OUT B). Saltan entre 0 y 60 V miles de veces por segundo, y por eso son la parte más ruidosa de la placa.

## 2. Zonas de cobre en lugar de pistas

### Qué es

Una **pista** es una línea de cobre de ancho fijo. Una **zona** es un área de cobre que llena el espacio disponible.

### Qué se hizo

Todas las conexiones de potencia (`+60V`, `GNDPWR`, `ms1` y `ms4`) son zonas. Ninguna es una pista.

### Por qué

El cobre se calienta cuando pasa corriente, y entre más delgado, más se calienta. Para 5 A, el cobre de afuera necesita unos **3 mm** de ancho. Pero las patas del transistor (encapsulado TO-220) están cada 2,54 mm y cada pad mide 1,9 mm.

![Comparación entre pista y polígono](figuras/pista_vs_poligono.svg)

*Figura 1. Tres formas de llegar a la pata central del transistor. El dibujo está a escala.*

- **A. Pista de 3 mm:** queda casi tocando las patas vecinas, que pueden estar a 60 V. KiCad no la acepta.
- **B. Pista de 1,97 mm:** es la más ancha que cabe, pero es delgada en todo el camino y se calienta más.
- **C. Zona:** se angosta solo donde pasa entre las patas y luego se abre. Es la mejor opción.

Las zonas también tienen otras ventajas: el calor se reparte en más cobre, la corriente entra al pad por todos los lados y KiCad respeta solo las distancias a los demás pads.

![Zonas reales de salida](figuras/poligonos_reales.png)

*Figura 2. Zonas de las salidas `ms1` (arriba) y `ms4` (abajo), en la cara de arriba y en la de abajo.*

> **Regla práctica.** Si la pista que necesita es más ancha que el pad, use una zona. Para señales pequeñas, use pistas.

¿Y por qué no hacer las zonas de salida enormes? Porque cambian de voltaje muy rápido y, entre más grandes, más ruido le pasan al resto de la placa. Deben ser tan anchas como pida la corriente, no más.

> **Para quien quiera el cálculo.** La norma IPC-2221 relaciona la corriente $I$ con el área de cobre $A$ (en mil²) y el calentamiento $\Delta T$ (en °C): $I = k \cdot \Delta T^{0.44} \cdot A^{0.725}$. Con $k = 0.048$ para cobre externo, 5 A y 10 °C de calentamiento, salen unos 2,8 mm de ancho en cobre de 1 oz. El tramo más angosto de las salidas en esta placa mide 3,7 mm.

## 3. Las tierras

### Qué es

La **tierra** es el punto de referencia de 0 V. En esta placa hay dos:

- `GND`: la del control (lado lógico).
- `GNDPWR`: la de potencia.

![Esquema de tierras](figuras/tierras.svg)

*Figura 3. Lado lógico a la izquierda y lado de potencia a la derecha. Solo el driver los une.*

### Qué se hizo

- Cada tierra tiene su propia zona de cobre, una a cada lado de la placa.
- Entre las dos queda una **franja de 2 mm sin cobre**, en las cuatro capas, por debajo de los drivers.
- Las fuentes de 12 V y de 60 V comparten `GNDPWR`.

### Por qué

- **El driver pasa la señal sin cable.** El UCC21520 es un driver **aislado**: la señal cruza por dentro del integrado, sin conexión eléctrica. Por eso las tierras pueden estar separadas.
- **El ruido se queda en la potencia.** Los transistores mueven pulsos grandes de corriente. Separadas, esos pulsos no pasan por la tierra del microcontrolador.
- **Protege el control.** Si un transistor se daña, los 60 V no tienen camino directo hacia el microcontrolador ni el computador.
- **Los 12 V necesitan la tierra de potencia.** El driver aplica 12 V entre la compuerta y la pata de abajo de Q2 y Q4, que está en `GNDPWR`.

> **Cuidado fuera de la placa:** la separación se pierde si los 5 V salen de la misma fuente de 12 V, si las fuentes comparten el negativo o si el osciloscopio toca las dos tierras a la vez.

La franja de 2 mm sirve para trabajar a 60 V. **No sirve para conectar la placa a la red eléctrica** (110 V o 220 V AC).

## 4. Las cuatro capas

### Qué se hizo

![Las cuatro capas de cobre](figuras/capas.png)

*Figura 4. El cobre de cada capa.*

| Capa | Qué lleva |
|---|---|
| F.Cu (arriba) | Pistas de compuerta, salidas y tierra |
| In1 (adentro) | Solo tierra: `GND` en un lado y `GNDPWR` en el otro |
| In2 (adentro) | Alimentación: `+5V`, `+12V` y `+60V` |
| B.Cu (abajo) | Salidas, algunas pistas y tierra |

### Por qué

- **Una capa entera de tierra.** Cada pista de la cara de arriba tiene la tierra justo debajo, a 0,2 mm. La corriente regresa por ahí, por el camino más corto, y eso reduce el ruido.
- **Con 2 capas no alcanza.** Las pistas de compuerta tendrían que cortar las zonas de potencia.

> **Límite de la placa: 5 A.** Los `+60V` van por una capa interna de cobre delgado (0,5 oz). Esa capa es la que más se calienta.

### Vías

| Dónde | Cuántas | Para qué |
|---|---|---|
| Salida `ms1` | 3 grandes (1,0 mm de agujero) | Pasar la corriente de salida de una cara a la otra |
| `GNDPWR` | 51 | Unir las tierras de potencia de las tres capas |
| `GND` | 67 | Unir las tierras de la lógica |

Una vía pequeña aguanta poca corriente. Por eso la salida usa tres vías grandes en lugar de una.

### Pads pegados a la zona

Normalmente KiCad une los pads a las zonas con cuatro «puentes» delgados, llamados **alivio térmico**. Así es más fácil soldar. En esta placa los pads van **pegados por completo**, porque esos puentes serían un cuello de botella para la corriente. La desventaja es que cuesta más soldar.

### Distancias de seguridad

| Entre | Distancia | Por qué |
|---|---|---|
| Redes de potencia | 0,6 mm | Lo que pide la norma IPC-2221 para 60 V |
| Lógica y potencia | 1,5 mm | Margen extra para el ruido |
| Las dos tierras | 2,0 mm | La franja que las separa |

## 5. Componentes

### Transistores IRF540N

Aguantan 100 V, así que hay margen sobre los 60 V del bus. Con 5 A se calientan mucho: **para 5 A necesitan disipador**. Por eso quedaron separados entre sí, para que cada uno lleve el suyo.

> La parte metálica del transistor está conectada a una de sus patas: en Q1 y Q3 tiene +60 V. Si varios comparten disipador, use un aislante entre cada transistor y el disipador.

### Resistencias de compuerta

- **10 Ω** (R4, R6, R9, R10): suavizan el encendido y evitan oscilaciones.
- **10 kΩ** (R3, R7, R11, R12): mantienen apagado el transistor cuando el driver no tiene alimentación.

### Condensador de arranque (bootstrap): C1 y C2

Los transistores de arriba (Q1 y Q3) necesitan 12 V **por encima de la salida** para encender. C1 y C2 guardan esa energía, y se recargan cada vez que conduce el transistor de abajo.

Son de 47 µF, un valor grande, para que no se descarguen aunque el transistor de arriba se quede encendido mucho tiempo.

> **Para quien quiera el cálculo.** Con la salida en alto durante medio ciclo de 60 Hz (8,3 ms), el condensador entrega unos 3,7 mA. La caída es $\Delta V = I \cdot t / C = 3.7\,mA \cdot 8.3\,ms / 47\,\mu F \approx 0.65\,V$, que es poca frente a 12 V.

### Condensadores del bus: C3 y C4

Son de poliéster (2,2 µF, 100 V) y están junto a los transistores. Entregan los pulsos rápidos de corriente que los cables largos de la fuente no alcanzan a dar.

## 6. Qué se puede mejorar

La placa funcionó desde el primer montaje. Estos puntos salieron al revisar los archivos y las hojas de datos. Sirven sobre todo a quien la arme con otros componentes.

1. **Tiempo muerto.** Es la pausa entre que se apaga un transistor y se enciende el otro del mismo lado. Hoy es de 100 ns y queda justo para el IRF540N. Para más margen, cambie R1 y R2 por 47 kΩ (unos 470 ns). No hay que cambiar la placa.
2. **No monte C5, C6, C9 ni C10.** La placa que funcionó no los lleva. Con 100 nF ponen lentas las señales de control.
3. **Desacople de 12 V.** Conviene poner un condensador cerámico de 10 µF y otro de 100 nF entre los pines 11 y 9 de cada driver, si el módulo no los trae.
4. **Condensador grande en el bus.** Con carga inductiva, agregue uno de al menos 470 µF, 100 V, cerca de J2.
5. **Huella del UCC21520.** Quedó más grande que el módulo real. Mida el módulo y corrija la huella.
6. **Borneras.** Encajan bien, pero conviene más separación entre bornes, por ejemplo 5,08 mm.
7. **Otros detalles:** pistas del condensador de arranque de U1 de 0,6 mm (hoy de 0,2 mm), diodos UF4007 en lugar de 1N4007, fusible en la entrada y puntos de prueba.

## 7. Por qué funcionó a la primera

1. Las reglas de KiCad se configuraron desde el principio y el DRC quedó en cero.
2. La potencia va por zonas de cobre, no por pistas.
3. El driver aislado separa el control del ruido de la potencia.
4. Hay una capa entera de tierra debajo de todo.
5. El driver no deja que los dos transistores de un lado conduzcan a la vez.
6. El circuito se probó antes en protoboard.

## Fuentes

- [Hoja de datos del UCC21520, Texas Instruments](https://www.ti.com/lit/ds/symlink/ucc21520.pdf)
- [Hoja de datos del IRF540N](https://www.logosfoundation.org/instrum_gwr/roro/Datasheets/IRF540N.pdf)
- IPC-2221B, *Generic Standard on Printed Board Design*
