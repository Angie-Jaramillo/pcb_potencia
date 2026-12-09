# PCB de potencia de 4 capas: guía para el curso

Material para diseñar y fabricar una PCB de potencia en KiCad. El ejemplo es un inversor monofásico en puente H (60 V, 5 A) del curso Electrónica de Potencia de la Universidad de Antioquia.

![Inversor en puente H](guias/figuras/render_superior.png)

## Aviso importante

**Esta placa la diseñaron estudiantes** como proyecto del curso Electrónica de Potencia. Se comparte con fines educativos y **puede tener errores**. No es un producto certificado ni un documento oficial de la Universidad de Antioquia.

Lo que ya conocemos:

- **Módulos UCC21520 (U1 y U2), error de medida:** la huella quedó más grande que el módulo real. En la placa, las dos filas de pines están a 22,5 mm. Mida su módulo y ajuste la huella antes de fabricar.
- **Borneras (J2 y J3), por mejorar:** encajan bien, pero lo ideal sería una separación mayor entre bornes. La actual es de 3,5 mm.

Antes de fabricar, mida sus componentes y compárelos con la placa impresa en papel a escala 1:1.

**Quien use este material es responsable de verificar todo el proceso:** esquemático, huellas, medidas, cálculos, archivos de fabricación, montaje y pruebas. Los autores no responden por daños, pérdidas o lesiones derivados de su uso. La placa trabaja con hasta 60 V y 5 A: úsela con supervisión.

## Guías

| Guía | PDF | Markdown |
|---|---|---|
| 1. De KiCad a la fábrica | [PDF](guias/pdf/01_Fabricar_PCB_4_capas.pdf) | [MD](guias/01_Fabricar_PCB_4_capas.md) |
| 2. Decisiones de diseño del puente H | [PDF](guias/pdf/02_Decisiones_de_diseno.pdf) | [MD](guias/02_Decisiones_de_diseno.md) |
| 3. Laboratorio: diseñar, armar y probar | [PDF](guias/pdf/03_Laboratorio.pdf) | [MD](guias/03_Laboratorio.md) |

Para presentar el proyecto en clase: [diapositivas en PDF](presentacion/PCB_de_potencia_4_capas.pdf).

> **Antes de fabricar el inversor tal como está**, lea la sección 6 de la Guía 2. Incluye cambios recomendados en el tiempo muerto y el desacople. **No monte C5, C6, C9 ni C10**: la placa probada no los lleva.

## Archivos

| Ruta | Contenido |
|---|---|
| `hardware/Inversor.kicad_pro` | Proyecto de KiCad 10 |
| `hardware/Inversor_esquematico.pdf` | Esquemático |
| `hardware/fabricacion/Inversor_gerbers.zip` | Gerbers y taladros para JLCPCB |
| `hardware/fabricacion/Inversor_BOM.csv` | Lista de componentes |
| `firmware/Modulacion.c` | SPWM bipolar para Raspberry Pi Pico (20 kHz, 60 Hz) |
| `presentacion/` | Diapositivas |
| `herramientas/md2pdf.py` | Convierte las guías a PDF |

## Regenerar los PDF

```
uv run --no-project --with markdown --with weasyprint --with ziamath \
    python herramientas/md2pdf.py guias guias/pdf
```

## Créditos

Proyecto del curso Electrónica de Potencia, Universidad de Antioquia, 2026. Grupo: Angie Paola Jaramillo Ortega, Mario Estrada y Pedro Lopez.

## Licencia

Hardware: CERN-OHL-P-2.0. Guías y diapositivas: CC BY 4.0. Código: MIT. Vea [LICENSE.md](LICENSE.md), que incluye el aviso de responsabilidad.
