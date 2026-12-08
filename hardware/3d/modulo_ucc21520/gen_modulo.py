"""Genera la tarjeta del módulo UCC21520 (UdeA) como PCB de KiCad para exportarla a STEP.
Coordenadas en vista superior, origen = pin 1 (INA), igual que la huella Inversor:UCC21520_Modulo_UdeA."""
import sys, pcbnew
from pcbnew import VECTOR2I, FromMM

OUT = sys.argv[1]
FP = '/usr/share/kicad/footprints'
OX, OY = 100.0, 100.0
P = 2.54; XR = 22.5; W, H = 25.6, 22.9
x0 = (XR - W) / 2; y0 = (7 * P - H) / 2
def V(x, y): return VECTOR2I(FromMM(OX + x), FromMM(OY + y))

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
b.GetDesignSettings().SetBoardThickness(FromMM(1.6))

def rect(xa, ya, xb, yb):
    for a, c in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*c))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.05)); b.Add(s)
rect(x0, y0, x0 + W, y0 + H)
# ranuras de aislamiento (medidas sobre la foto)
CX, CY = 11.6, 8.89                      # centro del SOIC-16W
rect(CX - 3.4, CY - 7.1, CX + 3.4, CY + 7.1)      # ventana bajo el chip
rect(19.75 - 2.15, CY - 0.95, 19.75 + 2.15, CY + 0.95)  # ranura entre VSSA y VDDB

def load(lib, name):
    f = pcbnew.FootprintLoad(f'{FP}/{lib}.pretty', name); f.SetFPID(pcbnew.LIB_ID(lib, name)); return f

u = load('Package_SO', 'SOIC-16W_7.5x10.3mm_P1.27mm')
u.SetReference('U1'); u.SetValue('UCC21520ADW'); u.SetPosition(V(CX, CY)); b.Add(u)

# regletas macho: plástico debajo de la tarjeta, pines hacia abajo
for ref, name, x, y in (('J1', 'PinHeader_1x08_P2.54mm_Vertical', 0, 0),
                        ('J2', 'PinHeader_1x03_P2.54mm_Vertical', XR, 0),
                        ('J3', 'PinHeader_1x03_P2.54mm_Vertical', XR, 5 * P)):
    f = load('Connector_PinHeader_2.54mm', name); f.SetReference(ref)
    f.SetPosition(V(x, y)); b.Add(f); f.Flip(V(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)

def text(t, x, y, size, just=None, layer=pcbnew.F_SilkS):
    tx = pcbnew.PCB_TEXT(b); tx.SetText(t); tx.SetPosition(V(x, y)); tx.SetLayer(layer)
    tx.SetTextSize(VECTOR2I(FromMM(size), FromMM(size))); tx.SetTextThickness(FromMM(size * 0.15))
    if just == 'L': tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if just == 'R': tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    b.Add(tx)
for i, n in enumerate(['INA', 'INB', 'VCCI', 'GND', 'DIS', 'DT', 'NC', 'VCCI']):
    text(n, 1.4, i * P, 1.0, 'L')
for n, yy in (('VDDA', 0), ('OUTA', P), ('VSSA', 2 * P), ('VDDB', 5 * P), ('OUTB', 6 * P), ('VSSB', 7 * P)):
    text(n, XR - 1.4, yy, 1.0, 'R')
text('UdeA', 13.0, 19.6, 1.6)
b.Save(OUT)
