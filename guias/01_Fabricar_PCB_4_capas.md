# Guía 1. Cómo hacer una PCB de 4 capas en KiCad y mandarla a fabricar

Esta guía es para quien **nunca ha diseñado una PCB**. Explica cada palabra nueva y va paso a paso, desde abrir KiCad hasta recibir la placa y encenderla por primera vez.

El ejemplo es un inversor en puente H hecho en el curso Electrónica de Potencia de la Universidad de Antioquia. Todos sus archivos están en el repositorio, así que puede abrirlos y comparar en cada paso. La [Guía 2](02_Decisiones_de_diseno.md) explica por qué la placa quedó así.

![Placa del inversor](figuras/render_superior.png)

*Figura 1. La placa del ejemplo, vista desde arriba en KiCad.*

> **Aviso.** Es un proyecto de estudiantes y puede tener errores. Quien use este material es responsable de verificar todo el proceso. El aviso completo está en el `README.md` y en `LICENSE.md`.

### Antes de pedir esta misma placa

- **Huella del UCC21520 (U1 y U2):** quedó **más grande que el módulo real**. En la placa, las dos filas de pines están a 22,5 mm. Mida su módulo y corrija la huella antes de fabricar (paso 3.5). Los Gerbers del repositorio tienen la huella original.

## 1. Lo básico

### 1.1 ¿Qué es una PCB?

Una PCB (*printed circuit board*, placa de circuito impreso) es una lámina de fibra de vidrio con caminos de cobre. Esos caminos reemplazan los cables de un protoboard: unen las patas de los componentes, que se sueldan sobre la placa.

![Partes de una PCB](figuras/partes_pcb.svg)

*Figura 2. Las partes de una PCB que va a ver en KiCad.*

### 1.2 Vocabulario

| Palabra | Qué significa |
|---|---|
| **Esquemático** | El dibujo del circuito con símbolos, como en clase |
| **Símbolo** | La representación de un componente en el esquemático |
| **Huella** (*footprint*) | El dibujo de un componente en la placa: dónde van sus pads y cuánto espacio ocupa |
| **Red** (*net*) | Todos los puntos que deben quedar conectados entre sí, por ejemplo «GND» |
| **Pad** | Zona de cobre donde se suelda una pata |
| **Pista** | Camino de cobre que une dos pads |
| **Vía** | Agujero con cobre que pasa una conexión de una capa a otra |
| **Zona o polígono** | Área de cobre grande; sirve para tierras y corrientes altas |
| **Plano** | Una zona que cubre casi toda una capa |
| **Capa** | Cada lámina de cobre. Esta placa tiene 4: dos por fuera y dos por dentro |
| **Serigrafía** | Letras y dibujos blancos impresos sobre la placa |
| **Máscara** | La pintura verde que cubre el cobre y deja libres solo los pads |
| **ERC y DRC** | Revisiones automáticas de KiCad: el ERC revisa el esquemático y el DRC la placa |
| **Gerbers** | Los archivos que se le envían a la fábrica |

### 1.3 Qué necesita

- **KiCad 10** o posterior, gratis en kicad.org. Las versiones anteriores no abren estos archivos.
- El repositorio descargado: en GitHub, botón verde *Code → Download ZIP*.
- Las hojas de datos (*datasheets*) de sus componentes, y si puede, los componentes en la mano para medirlos.

> **Sobre los menús.** Esta guía escribe los menús en inglés, con el nombre en español entre paréntesis. Si su KiCad está en español, busque el nombre parecido.

## 2. Conozca KiCad con el ejemplo

Antes de diseñar, abra el ejemplo y mírelo. Así aprende dónde está cada cosa.

1. Abra KiCad. Aparece el **gestor de proyectos**, una ventana pequeña con iconos.
2. Use *File → Open Project* (*Archivo → Abrir proyecto*) y elija `hardware/Inversor.kicad_pro`.
3. Haga doble clic en `Inversor.kicad_sch`. Se abre el **editor de esquemáticos**.
4. Vuelva al gestor y haga doble clic en `Inversor.kicad_pcb`. Se abre el **editor de PCB**.
5. En el editor de PCB, presione **Alt+3**. Se abre el **visor 3D**, que muestra cómo quedará la placa.

Para moverse en el esquemático y en la placa:

| Acción | Cómo |
|---|---|
| Acercar o alejar | Rueda del ratón |
| Desplazarse | Mantener presionada la rueda y arrastrar |
| Ver todo | Tecla **Home** |
| Mostrar u ocultar una capa | Panel *Appearance* (*Apariencia*), a la derecha |

**Pruebe esto:** en el panel de capas, deje visible solo `F.Cu` y luego solo `B.Cu`. Verá el cobre de cada cara por separado.

### Archivos de un proyecto

| Archivo | Qué es |
|---|---|
| `.kicad_pro` | El proyecto. Siempre se abre este |
| `.kicad_sch` | El esquemático |
| `.kicad_pcb` | La placa |
| `.pretty` | Carpeta con huellas propias |
| `.kicad_dru` | Reglas especiales de la placa |

## 3. Paso 1: el esquemático

![Esquemático del inversor](figuras/esquematico.png)

*Figura 3. Esquemático del inversor.*

### 3.1 Crear el proyecto

Use *File → New Project* (*Archivo → Nuevo proyecto*) y guárdelo en una carpeta propia. KiCad crea el esquemático y la placa vacíos.

### 3.2 Colocar componentes

| Tecla | Acción |
|---|---|
| **A** | Agregar un símbolo: escriba el nombre, por ejemplo `R`, `C` o `IRF540N` |
| **P** | Agregar alimentación o tierra: `GND`, `+5V`, `+12V` |
| **W** | Dibujar un cable |
| **L** | Poner una etiqueta: dos cables con la misma etiqueta quedan conectados |
| **R** | Girar el componente seleccionado |
| **E** | Editar el valor, por ejemplo `10k` |

Ordene el dibujo por bloques, como en el ejemplo: conectores, drivers y puente H.

### 3.3 Una regla importante: dos tierras

En un circuito de potencia, la tierra del control y la de potencia no deben ser la misma red. Use **dos símbolos distintos**, como en el ejemplo: `GND` para la lógica y `GNDPWR` para la potencia. Si usa el mismo símbolo en los dos lados, KiCad los une sin avisar.

### 3.4 Numerar los componentes

Use *Tools → Annotate Schematic* (*Herramientas → Anotar esquemático*). Cada componente recibe su nombre: R1, R2, C1…

### 3.5 Elegir las huellas

Cada símbolo necesita una huella. Use *Tools → Assign Footprints* (*Herramientas → Asignar huellas*).

- Elija la huella según el componente que va a **comprar**. Un mismo valor existe en varios tamaños.
- Compruebe la distancia entre patas en la hoja de datos o midiendo con calibrador.
- **Mida sobre todo los módulos.** En el ejemplo, la huella del UCC21520 quedó más grande que el módulo real.

### 3.6 Revisar con el ERC

Use *Inspect → Electrical Rules Checker* (*Inspeccionar → Comprobador de reglas eléctricas*) y presione *Run ERC*.

- **Error:** algo está mal conectado. Corríjalo.
- **Aviso:** puede ser normal, pero entienda por qué aparece.

**Ya quedó** cuando cada error y cada aviso está corregido o tiene una explicación clara. En el ejemplo quedan 4 errores y 2 avisos esperados: todos son de la alimentación del lado alto del driver, que flota con la salida en lugar de ir a tierra.

## 4. Paso 2: configurar la placa

Antes de poner componentes en la placa, se le dice a KiCad cuántas capas tiene y qué distancias debe respetar. Así le avisa de cada error mientras dibuja.

### 4.1 Lo más fácil: copiar la configuración del ejemplo

1. Abra su placa en el editor de PCB.
2. Vaya a *File → Board Setup* (*Archivo → Configuración de la placa*).
3. Presione *Import Settings from Another Board* (*Importar configuración de otra placa*) y elija `Inversor.kicad_pcb`.
4. Marque todas las opciones y acepte.
5. Copie también el archivo `Inversor.kicad_dru` en su carpeta, con el nombre de su proyecto. Por ejemplo, `MiPlaca.kicad_dru`.

Con eso quedan las 4 capas, las distancias y los anchos de pista del ejemplo.

### 4.2 Qué fue lo que copió

**Las capas.** La placa tiene 4 capas de cobre:

![Capas de la placa](figuras/stackup.svg)

*Figura 4. Las cuatro capas de cobre y el material entre ellas.*

**Las clases de red.** Son grupos de redes con las mismas reglas. Las redes de potencia llevan pistas anchas y más separación porque tienen 60 V y varios amperios:

| Clase | Ejemplos | Ancho de pista | Separación |
|---|---|---|---|
| POTENCIA | `+60V`, `GNDPWR`, salidas | 3 mm | 0,6 mm |
| LADO_ALTO | Compuertas altas | 0,5 mm | 0,6 mm |
| COMPUERTA | Compuertas bajas | 0,5 mm | 0,3 mm |
| ALIMENTACION | `+12V`, `+5V` | 0,6 mm | 0,3 mm |
| LOGICA | `GND`, `S1`, `S2` | 0,3 mm | 0,25 mm |

Se ven en *Board Setup → Net Classes* (*Configuración de la placa → Clases de red*).

**Las reglas especiales.** El archivo `.kicad_dru` agrega reglas que las clases no cubren. La principal pide 1,5 mm entre la lógica y la potencia.

## 5. Paso 3: pasar a la placa y ubicar componentes

### 5.1 Traer los componentes

En el editor de PCB presione **F8** (*Tools → Update PCB from Schematic*, *Herramientas → Actualizar PCB desde el esquemático*). Los componentes aparecen amontonados, unidos por líneas delgadas. Esas líneas no son cobre: solo indican qué falta conectar.

### 5.2 Dibujar el borde

1. Elija la capa `Edge.Cuts` en el panel de capas.
2. Dibuje un rectángulo con la herramienta de rectángulos.
3. Agregue agujeros de montaje en las esquinas: huella `MountingHole_3.2mm_M3`.

Las placas de menos de 100 × 100 mm suelen ser más baratas. El ejemplo mide 92 × 78 mm.

### 5.3 Ubicar los componentes

Mueva cada componente con **M** y gírelo con **R**. Siga este orden:

1. **Conectores**, en los bordes, con la entrada del cable hacia afuera.
2. **Separación entre lógica y potencia.** Decida qué lado es lógica y cuál es potencia. Solo los drivers aislados quedan sobre la línea que los divide.
3. **MOSFET y condensadores grandes**, juntos y con espacio para disipadores.
4. **Drivers y resistencias de compuerta**, cerca de los MOSFET.
5. **Condensadores pequeños de desacople**, pegados al pin que alimentan.

Presione **Alt+3** para ver el resultado en 3D. Mover algo ahora toma segundos; después de rutear, toma horas.

## 6. Paso 4: rutear (dibujar el cobre)

![Las cuatro capas de cobre](figuras/capas.png)

*Figura 5. El cobre de las cuatro capas del ejemplo.*

### 6.1 Herramientas

| Tecla | Acción |
|---|---|
| **X** | Dibujar una pista: clic en un pad, clic en el otro |
| **V** | Mientras dibuja una pista, poner una vía y seguir en la otra cara |
| **Ctrl+Shift+Z** | Dibujar una zona de cobre |
| **B** | Rellenar todas las zonas |
| **Supr** | Borrar lo seleccionado |

La capa activa se cambia en el panel de capas o con **Re Pág** y **Av Pág**.

### 6.2 Primero la potencia, con zonas

Las conexiones que llevan mucha corriente se hacen con **zonas**, no con pistas. La Guía 2 explica por qué.

1. Presione **Ctrl+Shift+Z** y haga clic donde empieza la zona.
2. En la ventana que aparece, elija la **red**, por ejemplo `GNDPWR`, y la **capa**.
3. En *Pad connections* (*Conexión de pads*) elija **Solid** (*Sólida*) para las zonas de potencia.
4. Dibuje el contorno con clics y doble clic para cerrar.
5. Presione **B**. La zona se llena y rodea sola los pads que no son de su red.

Si dos zonas se cruzan, gana la de mayor **prioridad**, un número que se pone en la misma ventana.

> **Error común:** dos zonas de la misma red en capas distintas **no quedan unidas solas**. Necesitan vías entre ellas. En una versión anterior de esta placa, la salida OUT A quedó desconectada por esto.

### 6.3 Después las señales

- **Compuertas:** pistas cortas de 0,5 mm, desde la resistencia hasta el MOSFET.
- **Lógica:** al final, sin cruzar al lado de potencia.

### 6.4 Vías de cosido

Agregue vías de la misma red repartidas por los planos de tierra. Unen las tierras de las distintas capas. El ejemplo tiene 51 en `GNDPWR` y 67 en `GND`.

## 7. Paso 5: revisar

### 7.1 El DRC

Use *Inspect → Design Rules Checker* (*Inspeccionar → Comprobador de reglas de diseño*), marque *Refill all zones* y *Test for parity between PCB and schematic*, y presione *Run DRC*.

| Pestaña | Qué revisa | Debe quedar |
|---|---|---|
| Violations | Distancias y anchos | 0 |
| Unconnected items | Conexiones que faltan | 0 |
| Schematic parity | Diferencias con el esquemático | 0, o avisos explicados |

Haga clic en cada problema y KiCad lo señala en la placa. En el ejemplo quedan 6 avisos de paridad inofensivos: dos pines del driver que no existen en el módulo y el texto de dos condensadores.

### 7.2 Revisión a mano

El DRC no sabe si una huella está mal medida. Revise usted:

- [ ] El orden de las patas del MOSFET (G, D, S) coincide con su hoja de datos.
- [ ] Diodos, electrolíticos y conectores tienen la polaridad marcada en la serigrafía.
- [ ] Midió los módulos UCC21520 y las filas de pines coinciden con la huella.
- [ ] Imprimió la placa en papel a tamaño real (*File → Print*, escala 1:1) y puso los componentes encima.
- [ ] Cada conector dice su tensión y hay una advertencia de alto voltaje.
- [ ] Otra persona revisó el diseño.

## 8. Paso 6: generar los archivos para la fábrica

El repositorio ya trae los del ejemplo en `hardware/fabricacion/Inversor_gerbers.zip`. Si cambió algo, genérelos así:

1. *File → Plot* (*Archivo → Trazar*). Formato: **Gerber**.
2. Marque estas capas: `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.Silkscreen`, `B.Silkscreen`, `F.Paste`, `B.Paste` y `Edge.Cuts`.
3. Marque *Check zone fills before plotting* (*Comprobar el relleno de zonas antes de trazar*).
4. Presione **Plot** (*Trazar*).
5. Presione **Generate Drill Files** (*Generar archivos de taladro*), formato Excellon, y luego **Generate**.
6. Comprima todos los archivos generados en un `.zip`.

> **No olvide las capas internas** (`In1.Cu` e `In2.Cu`). Sin ellas, la fábrica hace una placa de 2 capas o rechaza el pedido.

Para revisar el resultado, abra los archivos en **GerbView**, desde el gestor de proyectos de KiCad.

## 9. Paso 7: pedir la placa en JLCPCB

1. Entre a jlcpcb.com, cree una cuenta y presione *Order now*.
2. Suba el `.zip`. La página muestra la placa y detecta el tamaño.
3. Elija estas opciones:

| Opción | Qué elegir | Qué significa |
|---|---|---|
| Layers | **4** | Número de capas de cobre |
| Dimensions | 92 × 78 mm | Lo detecta solo; verifíquelo |
| PCB Qty | 5 | Cantidad; 5 suele ser el mínimo |
| Thickness | 1.6 mm | Grosor de la placa |
| Outer copper weight | **1 oz** | Grosor del cobre de afuera |
| Inner copper weight | **0.5 oz** | Grosor del cobre de adentro |
| Stackup | **JLC04161H-7628** | El apilado configurado en KiCad |
| Surface finish | LeadFree HASL | Acabado de los pads, sin plomo |
| Mark on PCB | Order number (specify position) | La fábrica pone su número donde dice `JLCJLCJLCJLC` |
| PCB Assembly | No | Los componentes se sueldan a mano |

Deje lo demás como viene. Antes de pagar:

- Mire **cada capa** en el visor de la página. Las dos internas deben verse con cobre.
- Si es su primera placa, pida la revisión del archivo (*Confirm production file*).
- Compare los envíos: a veces cuesta más el envío que la placa. Conviene juntar los pedidos de varios grupos.

### Impuestos en Colombia

Cuente con el **19 % de IVA desde el primer dólar** para paquetes que vienen de China. Las reglas cambian y las fuentes consultadas en diciembre de 2026 no coinciden en todo: **confirme con la DIAN o con la transportadora**.

**Pida la placa con 4 o 5 semanas de margen** antes de necesitarla.

## 10. Paso 8: comprar y soldar

La lista de componentes está en `hardware/fabricacion/Inversor_BOM.csv`. Tenga en cuenta:

- **Driver:** pida `UCC21520ADWR`.
- **Módulo:** la huella es para el módulo adaptador de la UdeA, no para el integrado suelto.
- **C1 y C2:** 47 µF, 63 V.
- **C5, C6, C9 y C10:** no los compre ni los monte. Aparecen en la lista, pero la placa que funcionó no los lleva.

Suelde de lo más bajo a lo más alto:

1. Condensadores SMD de la cara inferior: solo **C7 y C8**.
2. Resistencias y diodos.
3. Regletas y borneras.
4. Condensadores electrolíticos y de poliéster.
5. MOSFET, con sus disipadores.

> Las zonas de cobre grandes absorben mucho calor y cuesta soldar en ellas. Use un cautín de 60 W o más y punta ancha.

## 11. Paso 9: conectar la placa

![Diagrama de conexiones](figuras/conexiones.svg)

*Figura 6. Cómo se conecta todo. A la izquierda el control, arriba las fuentes y a la derecha la salida a dos transformadores en paralelo.*

### 11.1 Los conectores de la placa

| Conector | Pin | Qué va | Viene de |
|---|---|---|---|
| **J4** (lógica) | 1 | `GND` | GND del Pico (pin 23) |
| | 2 | `+5V` | VBUS del Pico (pin 40) |
| | 3 | `S1` | GPIO16 del Pico (pin 21) |
| | 4 | `S2` | GPIO17 del Pico (pin 22) |
| **J1** (drivers) | 1 | `GNDPWR` | Negativo de la fuente de 12 V |
| | 2 | `+12V` | Positivo de la fuente de 12 V |
| **J2** (bus) | 1 | `GNDPWR` | Negativo de la fuente de 60 V |
| | 2 | `+60V` | Positivo de la fuente de 60 V |
| **J3** (salida) | 1 | OUT A (`ms1`) | Va al transformador |
| | 2 | OUT B (`ms4`) | Va al transformador |

El Pico se alimenta por el cable USB del computador y le pasa esos 5 V a la placa por VBUS. El programa está en `firmware/Modulacion.c`.

> **Revise el pin 1** de cada conector en la serigrafía antes de conectar. Si invierte J1 o J2, puede dañar los drivers o los transistores.

### 11.2 La alimentación

La placa necesita tres fuentes:

| Fuente | Voltaje | Corriente | Para qué |
|---|---|---|---|
| USB del computador | 5 V | Menos de 50 mA | Lado lógico de los drivers |
| Fuente de 12 V | 12 V DC | 200 mA basta | Encender los transistores |
| Fuente del bus | 0 a 60 V DC, ajustable | Hasta 5 A | La potencia que sale por J3 |

**Las fuentes de 12 V y del bus deben ser aisladas.** Una fuente aislada es la que tiene su salida separada de la tierra del enchufe: entre su negativo y el pin de tierra del tomacorriente no hay conexión. Las fuentes de laboratorio suelen serlo; la mayoría tiene un borne verde de tierra aparte, que **no** se une al negativo.

¿Por qué importa? El computador y el osciloscopio están conectados a la tierra del enchufe. Si el negativo de una fuente también lo está, `GND` y `GNDPWR` quedan unidas por fuera de la placa y se pierde la separación que explica la Guía 2.

Para comprobar que una fuente es aislada: con ella **desconectada** del enchufe, mida con el multímetro en ohmios entre su borne negativo y el pin redondo de tierra de su enchufe. Debe marcar circuito abierto.

Además, las dos fuentes deben tener **límite de corriente**, para que un error no queme la placa.

## 12. Paso 10: encender por primera vez

> **Seguridad.** 60 V DC con varios amperios pueden causar choques y quemaduras. Use gafas, trabaje acompañado y descargue los condensadores antes de tocar la placa.

> **Osciloscopio.** La pinza negra está conectada a la tierra de la red eléctrica. **Nunca** la ponga en OUT A ni en OUT B: puede causar un cortocircuito.

Use fuentes con **límite de corriente** y encienda por partes:

1. **Sin energía:** con el multímetro, compruebe que no haya corto entre `+60V` y `GNDPWR`, entre `+12V` y `GNDPWR`, ni entre `+5V` y `GND`.
2. **Solo 5 V**, con límite de 100 mA.
3. **Agregue 12 V**, con límite de 200 mA.
4. **Conecte el control** y mire en el osciloscopio que las compuertas bajas cambien entre 0 y 12 V.
5. **Bus a 12 V**, con límite de 200 mA y una resistencia de carga.
6. **Suba despacio**: 12, 24, 36, 48 y 60 V. En cada paso revise corriente y temperatura.

Para apagar, siga el orden inverso: primero el bus, luego 12 V y por último 5 V.

| Si pasa esto | Revise |
|---|---|
| La fuente del bus llega al límite de corriente | Que no conduzcan a la vez los dos MOSFET de una rama |
| No hay señal en ninguna compuerta | Que lleguen 5 V y 12 V, y que S1 y S2 no estén altas al mismo tiempo |
| No hay señal en las compuertas altas | El MOSFET bajo de esa rama debe encender primero para cargar el condensador de arranque |
| Un MOSFET se calienta más que los otros | El disipador, o que su compuerta reciba bien la señal |

## 13. Paso 11: prueba con transformadores (12 V a 110 V)

Con un transformador de 110 V a 12 V conectado **al revés**, el inversor puede alimentar aparatos de 110 V AC: los 12 V entran por el lado de baja y salen unos 110 V por el lado de alta.

Para tener más potencia se usan **dos transformadores iguales en paralelo**, como en la figura 6: los dos lados de 12 V van juntos a J3 y los dos lados de 110 V van juntos a la carga. Así cada transformador lleva la mitad de la corriente.

> **Peligro.** El lado de 110 V es tan peligroso como un tomacorriente. No lo toque con la placa encendida, use cables con aislamiento y conecte la carga **antes** de encender.

### 13.1 Cuánto voltaje poner en el bus

El inversor no entrega todo el voltaje del bus. Con el programa del repositorio (índice de modulación 0,9), la parte de 60 Hz de la salida es aproximadamente:

$$V_{salida} \approx \frac{0.9 \cdot V_{bus}}{\sqrt{2}} \approx 0.64 \cdot V_{bus}$$

| Voltaje del bus | Salida (lado de 12 V) | Lado de 110 V, aproximado |
|---|---|---|
| 10 V | 6,4 V | 58 V |
| 15 V | 9,5 V | 87 V |
| **19 V** | **12 V** | **110 V** |
| 60 V | 38 V | **350 V: destruye la carga** |

> **No ponga el bus a 60 V con el transformador.** Para obtener 110 V basta con unos 19 V. Con 60 V, el lado de alta llega a unos 350 V.

La tabla supone transformadores de relación exacta 110:12. Dos transformadores en paralelo dan el mismo voltaje que uno solo. Los transformadores reales dan un poco más sin carga, así que suba el bus de a poco y mida.

### 13.2 Pasos

1. **Sin transformador.** Conecte una resistencia de carga en J3 y encienda como en el paso 10, con el bus en 10 V. Revise que la corriente de la fuente sea estable y que ningún transistor se caliente.
2. **Pruebe cada transformador solo**, por el lado de 12 V y sin nada en el lado de 110 V. Bus en 5 V. Mida los dos lados y divida: esa es la relación real. Los dos transformadores deben dar casi lo mismo.
3. **Ponga los transformadores en paralelo** siguiendo la sección 13.3. Hágalo con el bus apagado.
4. **Conecte la carga** de 110 V. Empiece con algo pequeño, como un bombillo incandescente de 25 W.
5. **Suba el bus despacio** hasta que el lado de alta marque 110 V. Anote el voltaje del bus, la corriente de la fuente y la temperatura de los transistores.

> **Mida con el multímetro, no con el osciloscopio,** entre OUT A y OUT B y en el lado de 110 V. La pinza negra del osciloscopio va a la tierra del enchufe y haría un cortocircuito. Para ver la forma de onda se necesita una punta diferencial.

### 13.3 Cómo poner dos transformadores en paralelo

1. **Use dos transformadores iguales:** misma marca, mismo modelo y mismo voltaje. Si uno da más voltaje que el otro, circula corriente entre ellos aunque no haya carga, y se calientan.
2. **Una los lados de 12 V:** un cable de cada transformador a OUT A y el otro a OUT B.
3. **Encuentre la fase correcta del lado de 110 V.** Una solo **un** cable de 110 V del transformador 1 con **un** cable de 110 V del transformador 2. Encienda con el bus en 5 V y mida con el multímetro en AC entre los dos cables de 110 V que quedaron sueltos:
   - **Cerca de 0 V:** la fase es correcta. Apague y una esos dos cables.
   - **El doble del voltaje de un transformador:** están al revés. Apague, intercambie los dos cables de 110 V de **uno** de los transformadores y repita la medida.
4. **Marque los cables** de cada transformador para no confundirlos después. En la figura 6, los puntos (•) marcan los extremos que van juntos.

> **Si une los lados de 110 V al revés,** los dos transformadores quedan en cortocircuito entre sí: la fuente del bus llega al límite de corriente y los transformadores se calientan. Por eso esa prueba se hace con el bus en 5 V.

### 13.4 Cuánta carga aguanta

Por el lado de 12 V pasa mucha más corriente que por el de 110 V. Por ejemplo, un bombillo de 25 W pide unos 0,23 A a 110 V, pero **unos 2,1 A** a 12 V, más las pérdidas del transformador.

- **Los transformadores:** cada uno tiene un límite, su potencia en VA, que viene en la etiqueta. Con dos iguales en paralelo, el límite es la suma: dos de 30 VA aguantan unos 60 VA.
- **La placa:** aguanta hasta 5 A en el lado de 12 V, con o sin transformadores en paralelo. Eso son unos **50 W** en el lado de 110 V.

La potencia máxima es la menor de las dos. Poner transformadores en paralelo sirve cuando uno solo no alcanza para lo que puede dar la placa; no sube los 5 A de la placa.

## Fuentes

- [Capacidades de fabricación de JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities)
- [Hoja de datos del UCC21520, Texas Instruments](https://www.ti.com/lit/ds/symlink/ucc21520.pdf)
- [IVA en importaciones inferiores a 200 dólares, Gerencie](https://www.gerencie.com/cobro-de-iva-en-importaciones-inferiores-a-200-dolares.html)
