# PCB de potencia de 4 capas: guía para el curso

Material para diseñar y fabricar una PCB de potencia en KiCad. El ejemplo es un inversor monofásico en puente H (60 V, 5 A) del curso Electrónica de Potencia de la Universidad de Antioquia.

![Inversor en puente H](guias/figuras/render_perspectiva.png)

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

Inversor: Angie Paola Jaramillo Ortega, Mario Estrada y Pedro Lopez, con Julian Sanchez en el diseño de la PCB. Universidad de Antioquia, 2026.
