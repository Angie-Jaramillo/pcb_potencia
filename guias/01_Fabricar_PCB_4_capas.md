# Guía 1. De KiCad a la fábrica: una PCB de potencia de 4 capas

Esta guía recorre el proceso completo, desde el proyecto vacío hasta la placa probada en el laboratorio. El ejemplo es un inversor monofásico en puente H diseñado en el curso Electrónica de Potencia de la Universidad de Antioquia. La [Guía 2](02_Decisiones_de_diseno.md) explica por qué la placa es como es.

![Cara superior del inversor](figuras/render_superior.png)

*Figura 1. Placa de ejemplo: 92 × 78 mm, 4 capas, bus de 60 V y 5 A.*

**Hay dos formas de usarla:**

- **Fabricar el inversor tal como está.** Lea primero la sección 6 de la Guía 2 (mejoras pendientes), revise el apartado «Antes de pedir esta placa» y luego vaya al paso 7.
- **Diseñar otra placa de potencia.** Siga todos los pasos y use el inversor como referencia.

> **Aviso.** Es un proyecto de estudiantes y puede tener errores. Quien use este material es responsable de verificar todo el proceso. El aviso completo está en el `README.md` y en `LICENSE.md`.

### Antes de pedir esta placa

- **Huella del UCC21520 (U1 y U2):** quedó **más grande que el módulo real**. En la placa, las dos filas de pines están a 22,5 mm. Mida su módulo, corrija la huella `UCC21520_Modulo_UdeA`, actualice la placa, revise el ruteo, pase el DRC y genere Gerbers nuevos. El `.zip` del repositorio tiene la huella original.
- **Borneras (J2 y J3):** encajan bien, pero lo ideal sería una separación mayor entre bornes que los 3,5 mm actuales.

## 1. Preparar el proyecto

1. Instale **KiCad 10** o posterior. Las versiones anteriores no abren estos archivos.
2. Descargue el repositorio y abra `hardware/Inversor.kicad_pro`. Abra siempre el proyecto, no los archivos sueltos: las clases de red y las huellas propias dependen de él.
3. Para una placa nueva, use *File → New Project* y guarde en la misma carpeta las huellas propias (`.pretty`) y los modelos 3D. Use rutas con `${KIPRJMOD}` para que el proyecto abra en cualquier computador.

## 2. Dibujar el esquemático

![Esquemático del inversor](figuras/esquematico.png)

*Figura 2. Esquemático del inversor.*

1. Separe el circuito en bloques: conectores, drivers y puente H.
2. Dé un **nombre a cada red importante** (`+60V`, `ms1`, `g1`). Las reglas de la placa se asignan por nombre de red.
3. Use **símbolos de tierra distintos** para tierras distintas. Aquí son `GND` (lógica) y `GNDPWR` (potencia). Si usa el mismo símbolo, KiCad las une.
4. Asigne las huellas con *Tools → Assign Footprints*. Mida los componentes que ya tiene, sobre todo borneras, condensadores y módulos.
5. Ejecute *Inspect → Electrical Rules Checker* (ERC) y explique cada aviso antes de seguir.

> **En el ejemplo** el ERC muestra 4 errores «Input Power pin not driven» y 2 avisos «ground pin not ground». Todos están en VDDA y VSSA, la alimentación flotante del lado alto. Son esperados: ese lado se alimenta del condensador de bootstrap y su referencia es el nodo de salida, no una tierra.

## 3. Configurar la placa antes de ubicar componentes

Todo está en *File → Board Setup*. Hacerlo al principio evita rehacer el ruteo.

### 3.1 Capas (Physical Stackup)

Elija 4 capas de cobre y copie los espesores del fabricante. El ejemplo usa el apilado **JLC04161H-7628** de JLCPCB.

![Apilado de la placa](figuras/stackup.svg)

*Figura 3. Apilado y función de cada capa.*

### 3.2 Restricciones (Constraints)

El ejemplo se mantiene lejos de los límites del fabricante:

| Parámetro | Valor en el ejemplo |
|---|---|
| Pista mínima | 0,2 mm |
| Separación mínima | 0,2 mm |
| Vía mínima (diámetro / taladro) | 0,6 / 0,3 mm |
| Cobre al borde de la placa | 0,5 mm |

### 3.3 Clases de red (Net Classes)

| Clase | Redes | Pista | Separación | Vía |
|---|---|---|---|---|
| POTENCIA | `+60V`, `ms1`, `ms4`, `GNDPWR` | 3,0 mm | 0,6 mm | 1,5 / 1,0 mm |
| LADO_ALTO | VDDA, OUTA, `g1`, `g4` | 0,5 mm | 0,6 mm | 0,8 / 0,4 mm |
| COMPUERTA | OUTB, `g2`, `g3` | 0,5 mm | 0,3 mm | 0,8 / 0,4 mm |
| ALIMENTACION | `+12V`, `+5V`, ánodos del bootstrap | 0,6 mm | 0,3 mm | 0,8 / 0,4 mm |
| LOGICA | `GND`, `S1`, `S2`, DT | 0,3 mm | 0,25 mm | 0,6 / 0,3 mm |

El ancho de pista de una clase es el valor **inicial** al rutear, no un mínimo. Para exigirlo hace falta una regla personalizada.

### 3.4 Reglas personalizadas (Custom Rules)

El archivo `Inversor.kicad_dru` agrega lo que las clases no expresan. Por ejemplo, 1,5 mm entre lógica y potencia:

```
(rule "Aislamiento logica-potencia"
  (condition "A.NetClass == 'LOGICA' &&
    (B.NetClass == 'POTENCIA' || B.NetClass == 'LADO_ALTO')")
  (constraint clearance (min 1.5mm)))
```

## 4. Ubicar los componentes

Pase el esquemático a la placa con *Tools → Update PCB from Schematic* (F8) y ubique en este orden:

1. **Contorno y agujeros de montaje.** Dibuje el borde en `Edge.Cuts`. Con menos de 100 × 100 mm suele aplicar la tarifa económica.
2. **Conectores**, en los bordes y con la entrada de cable hacia afuera.
3. **Barrera de aislamiento.** Trace una línea imaginaria: lógica a un lado, potencia al otro. Solo los drivers aislados la cruzan.
4. **MOSFET y condensadores del bus**, lo más juntos posible y con espacio para los disipadores.
5. **Drivers y red de compuerta**, cerca de los MOSFET.
6. **Condensadores de desacople**, pegados al pin que alimentan.

Revise el resultado en el visor 3D (Alt+3) antes de rutear. Mover un MOSFET ahora toma segundos.

## 5. Rutear

![Las cuatro capas de cobre](figuras/capas.png)

*Figura 4. Las cuatro capas de cobre, vistas desde arriba.*

1. **Primero la potencia, con zonas.** Use *Place → Draw Filled Zones* (Ctrl+Shift+Z), elija red y capa, y dibuje el polígono.
2. **Prioridades.** Cuando dos zonas se traslapan, gana la de prioridad más alta. Los polígonos de salida tienen prioridad 1 a 5 y el plano de tierra, 0.
3. **Conexión a los pads.** En las redes de potencia use *Pad connections: Solid*.
4. **Compuertas**, cortas y de 0,5 mm.
5. **Lógica**, al final y sin cruzar la barrera.
6. **Vías de cosido**, para unir los planos de tierra de las distintas capas.
7. Presione **B** para rellenar las zonas. Repítalo después de cada cambio.

> **Error frecuente:** dos zonas de la misma red en capas distintas **no** quedan unidas por tener el mismo nombre. Hace falta una vía o un pad pasante. En una versión anterior de esta placa, la salida OUT A quedó desconectada por eso, y se corrigió con 3 vías de 1,5 / 1,0 mm.

## 6. Verificar

Ejecute *Inspect → Design Rules Checker* con las opciones de rellenar zonas y de comparar con el esquemático.

| Resultado | Debe ser | En el ejemplo |
|---|---|---|
| Violations | 0 | 0 |
| Unconnected items | 0 | 0 |
| Schematic parity | 0, o avisos explicados | 6 avisos |

Los 6 avisos del ejemplo son inofensivos: los pines 12 y 13 del UCC21520 no existen en el módulo, y el texto de valor de C1 y C2 es distinto.

**Revisión manual**, porque el DRC no detecta errores de diseño:

- [ ] El orden G-D-S coincide con la hoja de datos del MOSFET.
- [ ] La polaridad de diodos, electrolíticos y conectores está en la serigrafía.
- [ ] Midió los módulos UCC21520 y las filas de pines coinciden con la huella.
- [ ] Imprimió la placa a escala 1:1 y probó los componentes sobre el papel.
- [ ] Cada conector indica su tensión y hay una advertencia de alto voltaje.
- [ ] Otra persona revisó el diseño.

## 7. Generar los archivos de fabricación

El repositorio ya incluye los del ejemplo en `hardware/fabricacion/Inversor_gerbers.zip`. Si cambia algo, genérelos de nuevo:

1. Vaya a *File → Plot*, formato **Gerber**.
2. Seleccione las 4 capas de cobre, `F/B.Mask`, `F/B.Silkscreen`, `F/B.Paste` y `Edge.Cuts`.
3. Active *Check zone fills before plotting* y *Subtract soldermask from silkscreen*. Presione **Plot**.
4. Presione **Generate Drill Files**: formato Excellon, en milímetros.
5. Abra los archivos en **GerbView** y revise cada capa.
6. Comprima todo en un `.zip`.

| Archivo | Contenido |
|---|---|
| `.gtl`, `.g1`, `.g2`, `.gbl` | Cobre: superior, interna 1, interna 2, inferior |
| `.gts`, `.gbs` | Máscara antisoldante |
| `.gto`, `.gbo` | Serigrafía |
| `.gtp`, `.gbp` | Pasta (solo para esténcil) |
| `.gm1` | Contorno |
| `-PTH.drl`, `-NPTH.drl` | Taladros metalizados y sin metalizar |

> **No olvide** las dos capas internas. En este proyecto se llaman `GND` (In1) y `PWR` (In2).

## 8. Pedir la placa en JLCPCB

Suba el `.zip` en jlcpcb.com y elija estas opciones. Los nombres pueden variar un poco en la página.

| Opción | Valor | Motivo |
|---|---|---|
| Base material | FR-4 | Estándar |
| Layers | **4** | Debe coincidir con los Gerber |
| Dimensions | 92 × 78 mm | Verifique que la detecte bien |
| PCB Qty | 5 | Suele ser el mínimo |
| Thickness | 1.6 mm | La del apilado |
| Outer copper weight | **1 oz** | Es la del diseño; con 2 oz cambian los mínimos |
| Inner copper weight | **0.5 oz** | Es la del diseño |
| Stackup | **JLC04161H-7628** | El configurado en KiCad |
| Impedance control | No | No hay señales de alta velocidad |
| Surface finish | LeadFree HASL | Sin plomo y económico |
| Via covering | Tented | Vías cubiertas con máscara |
| Mark on PCB | Order number (specify position) | La fábrica usa el texto `JLCJLCJLCJLC` |
| PCB Assembly | No | Se suelda a mano |

Antes de pagar:

1. Revise **cada capa** en el visor de Gerber de la página. Las internas no deben aparecer en blanco ni invertidas.
2. Pida la revisión del archivo de producción (*Confirm production file*) si es su primera placa.
3. Compare los envíos. Suele costar más el envío que la placa, así que conviene juntar los pedidos del grupo.

### Importación a Colombia

Cuente con el **19 % de IVA desde el primer dólar** para envíos que vienen de China. La exención hasta 200 USD depende de tener un tratado que la incluya. Para el arancel, la regla general encontrada es que se cobra por encima de 200 USD, pero las fuentes consultadas no coinciden del todo. Esto se consultó en diciembre de 2026 y hay proyectos de ley en trámite: **confirme con la DIAN o la transportadora**. No divida un pedido para evitar impuestos, porque es sancionable.

Para el semestre, **pida la placa al menos 4 o 5 semanas antes** de necesitarla. Es un margen de planeación, no un plazo del fabricante.

## 9. Comprar y soldar

La lista de compra está en `hardware/fabricacion/Inversor_BOM.csv`. Tenga en cuenta:

- **Driver:** pida `UCC21520ADWR`. TI marca el `UCC21520ADW` como obsoleto; es el mismo integrado en otro empaque de venta.
- **Módulo:** la huella es para el módulo adaptador de la UdeA, no para el integrado suelto, y quedó más grande que el módulo real. Mídalo antes de fabricar.
- **C5, C6, C9 y C10:** no los compre ni los monte. Aparecen en el BOM, pero la placa probada no los lleva.
- **C1 y C2:** 47 µF, 63 V. El BOM no muestra la tensión.
- **D1 y D2:** prefiera `UF4007` en lugar de `1N4007`. Usa la misma huella.

Orden de soldadura, de menor a mayor altura:

1. SMD de la cara inferior: solo **C7 y C8**. Deje vacíos C5, C6, C9 y C10 (sección 6.1 de la Guía 2).
2. Resistencias y diodos.
3. Regletas y borneras.
4. Electrolíticos y poliéster.
5. MOSFET, con sus disipadores.

> Todas las zonas tienen conexión sólida, así que los planos absorben mucho calor. Use un cautín de 60 W o más, punta ancha y, si puede, precalentamiento.

## 10. Primer encendido

> **Seguridad.** Con 60 V DC y varios amperios hay riesgo de choque, quemaduras y proyección de partículas. Use gafas, trabaje acompañado y descargue C3 y C4 antes de tocar la placa.

> **Osciloscopio.** La pinza de tierra está unida a la tierra de la red. **Nunca** la conecte a OUT A u OUT B: puede crear un cortocircuito. Para las compuertas altas y la salida use sonda diferencial. Tampoco conecte a la vez una pinza a `GND` y otra a `GNDPWR`, porque une los dos dominios.

1. **Sin energía.** Mida que no haya corto entre +60V y GNDPWR, +12V y GNDPWR, ni +5V y GND. Entre GND y GNDPWR no debe haber continuidad.
2. **Solo 5 V**, con límite de 100 mA.
3. **Agregue 12 V**, con límite de 200 mA y sin bus.
4. **Compuertas bajas.** Aplique S1 y S2, y mida `g2` y `g3` respecto a GNDPWR. Deben ir de 0 a 12 V.
5. **Tiempo muerto.** Compruebe que los dos MOSFET de una rama nunca conducen a la vez. Mida `g1` contra `ms1` y `g2` contra `GNDPWR` con sondas diferenciales.
6. **Bus a 12 V**, con límite de 200 mA y carga resistiva de unos 100 Ω.
7. **Suba por etapas:** 12, 24, 36, 48 y 60 V. Revise corriente y temperatura en cada una.
8. **Al final, la carga inductiva**, con un electrolítico externo en el bus (sección 6.4 de la Guía 2).

Para apagar, siga el orden inverso: primero el bus de 60 V, luego 12 V y por último la lógica.

| Síntoma | Causa probable |
|---|---|
| La fuente del bus entra en límite de corriente | Tiempo muerto insuficiente o MOSFET en corto |
| No hay señal en las compuertas altas | El bootstrap no carga: el MOSFET bajo de esa rama debe conducir primero |
| No hay señal en ninguna compuerta | Falta 5 V o 12 V, o S1 y S2 están altas a la vez |
| La salida cae a baja frecuencia | C1 o C2 se descargan durante el semiciclo |
| Un MOSFET se calienta más que los demás | Disipador flojo o compuerta con conmutación lenta |

## 11. Adaptarla a otro proyecto

| Si cambia… | Revise… |
|---|---|
| Más de 5 A | Plano de +60V (es el límite), vías de `ms1`, borneras y disipadores |
| Más de 60 V | MOSFET, C3 y C4, separación de 0,6 mm y barrera |
| Otra frecuencia de conmutación | Pérdidas en los MOSFET, bootstrap (C1 y C2) y diodos D1 y D2 |
| Otro MOSFET | Orden de pines, carga de compuerta y tiempo muerto |
| Conexión a la red eléctrica | **No use esta placa.** Requiere otro diseño de aislamiento |

## Fuentes

- [Capacidades de fabricación de JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities)
- [Hoja de datos del UCC21520, Texas Instruments](https://www.ti.com/lit/ds/symlink/ucc21520.pdf)
- [IVA en importaciones inferiores a 200 dólares, Gerencie](https://www.gerencie.com/cobro-de-iva-en-importaciones-inferiores-a-200-dolares.html)
