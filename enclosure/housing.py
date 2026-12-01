# Two-part printable housing for systemair-rs485 (rev A board).
#
#   lid  : covers the board, two studs land on the PCB at H1/H2. Print upside down (ceiling on the bed), no supports.
#   base : flat plate that drops inside the lid walls, two bosses under H1/H2, counterbored screw holes underneath.
#
# Screws (from below, through base + PCB into the lid studs):
#   LCSC C357491  PB2.6x10 pan head flat-point tapping screw (preferred, ~5.9 mm in the stud)
#   LCSC C5333863 BA2.6x8  pan head tapping screw, 5 mm head (fallback, ~3.9 mm in the stud)
#
# Coordinates: KiCad board coordinates (mm), X = kx, Y = -ky, Z = 0 at the PCB bottom, 1.6 at the top,
# so the parts line up with `kicad-cli pcb export step` of the board.
#
# Usage: python housing.py [out_dir]   (needs cadquery-ocp: pip install cadquery-ocp)
import os, sys, math
from OCP.gp import gp_Trsf, gp_Ax1, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

# ---- board facts (from systemair-rs485.kicad_pcb)
BX0, BX1, BY0, BY1 = 100.0, 147.6, 100.0, 151.0      # outline, KiCad x / y (y down)
PCB_T = 1.6
HOLES = [(104.0, 103.4), (144.2, 134.5)]              # H1, H2 (2.7 mm, M2.5)
JACKS_X = (117.6, 140.2)                              # J1 left .. J2 right, mouths flush with the bottom edge
JACKS_BACK = 138.0                                    # back of the LXWCONN 55A-1X1-4P4C bodies (14.55 mm tall)
C1_TOP = PCB_T + 7.7                                  # tallest part under the lid (jacks and J3 stick out)
TERM_X = (101.95, 116.52)                             # J3 body x range, wire entries at the bottom edge
LABELS_Y = 141.2                                      # keep the A / B / 0V / 24V silk visible
USB_X = 137.1                                         # XIAO USB-C centre x, sticks out of the top edge by 2.3 mm

# ---- housing parameters
WALL = 2.0
CLR_SIDE, CLR_FRONT, CLR_BACK = 0.5, 0.5, 1.0         # back: the XIAO PCB overhangs the board edge by 0.8 mm
UNDER = 3.5                                           # gap under the PCB (J3 pins stick out 2.9 mm)
PLATE = 2.0                                           # base plate thickness
TOP_CLR = 0.7                                         # above C1
FIT = 0.2                                             # base plate to lid wall gap
STUD_D, PILOT_D, PILOT_DEPTH = 5.4, 2.2, 8.0          # lid studs (fit inside the 6 mm hole courtyard)
BOSS_D, SCREW_CLR_D = 7.0, 2.9                        # base bosses
CBORE_D, CBORE_TOP = 5.8, -2.5                        # head counterbore; 2.5 mm of boss stays under the PCB
R_IN = 1.5                                            # inner corner radius

Z_BOT = -UNDER - PLATE                                # -5.5, bottom of both parts
Z_CEIL = C1_TOP + TOP_CLR                           # inside of the lid ceiling
Z_TOP = Z_CEIL + WALL

def Y(ky): return -ky
def box(x0, y0, z0, x1, y1, z1):                      # x, KiCad y, z
    return BRepPrimAPI_MakeBox(gp_Pnt(min(x0, x1), min(Y(y0), Y(y1)), z0), gp_Pnt(max(x0, x1), max(Y(y0), Y(y1)), z1)).Shape()
def cyl(x, ky, z0, z1, d):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, Y(ky), z0), gp_Dir(0, 0, 1)), d / 2, z1 - z0).Shape()
def fuse(a, *bs):
    for b in bs: a = BRepAlgoAPI_Fuse(a, b).Shape()
    return a
def cut(a, *bs):
    for b in bs: a = BRepAlgoAPI_Cut(a, b).Shape()
    return a
def rrect(x0, y0, x1, y1, r, z0, z1):                 # rounded rectangle prism
    return fuse(box(x0 + r, y0, z0, x1 - r, y1, z1), box(x0, y0 + r, z0, x1, y1 - r, z1),
                *[cyl(x, y, z0, z1, 2 * r) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)])

# cavity (inside of the lid walls)
CX0, CX1 = BX0 - CLR_SIDE, BX1 + CLR_SIDE
CY0, CY1 = BY0 - CLR_BACK, BY1 + CLR_FRONT

# ---- lid
lid = cut(rrect(CX0 - WALL, CY0 - WALL, CX1 + WALL, CY1 + WALL, R_IN + WALL, Z_BOT, Z_TOP),
          rrect(CX0, CY0, CX1, CY1, R_IN, Z_BOT - 1, Z_CEIL))
lid = fuse(lid, *[cyl(x, y, PCB_T, Z_CEIL + 0.1, STUD_D) for x, y in HOLES])
lid = cut(lid,
          *[cyl(x, y, PCB_T - 1, PCB_T + PILOT_DEPTH, PILOT_D) for x, y in HOLES],
          # one opening for J3, J1 and J2 (no room for walls between them): front wall and ceiling.
          # The RJ jacks stick up through the lid; J3 is open for wires and a screwdriver, its labels stay visible.
          box(JACKS_X[0] - 0.4, JACKS_BACK - 0.4, PCB_T - 0.3, JACKS_X[1] + 0.4, CY1 + WALL + 1, Z_TOP + 1),
          box(TERM_X[0] - 0.4, LABELS_Y, PCB_T - 0.3, JACKS_X[0], CY1 + WALL + 1, Z_TOP + 1),
          # USB-C through the back wall: fits a cable plug's overmold, also with the XIAO on headers
          box(USB_X - 6.5, CY0 - WALL - 1, 0.5, USB_X + 6.5, CY0 + 0.1, Z_CEIL))

# ---- base
base = rrect(CX0 + FIT, CY0 + FIT, CX1 - FIT, CY1 - FIT, max(R_IN - FIT, 0.3), Z_BOT, Z_BOT + PLATE)
base = fuse(base, *[cyl(x, y, Z_BOT, 0.0, BOSS_D) for x, y in HOLES])
base = cut(base, *[cyl(x, y, Z_BOT - 1, 1.0, SCREW_CLR_D) for x, y in HOLES],
                 *[cyl(x, y, Z_BOT - 1, CBORE_TOP, CBORE_D) for x, y in HOLES])

def export(shape, name, flip):
    # STEP in board coordinates (lines up with the board's STEP); STL in print orientation, centred, on the bed (Z = 0)
    w = STEPControl_Writer(); w.Transfer(shape, STEPControl_AsIs); w.Write(os.path.join(OUT, name + '.step'))
    t = gp_Trsf()
    if flip: t.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(1, 0, 0)), math.pi)
    s = BRepBuilderAPI_Transform(shape, t, True).Shape()
    b = Bnd_Box(); BRepBndLib.Add_s(s, b); p0, p1 = b.CornerMin(), b.CornerMax()
    m = gp_Trsf(); m.SetTranslation(gp_Vec(-(p0.X() + p1.X()) / 2, -(p0.Y() + p1.Y()) / 2, -p0.Z()))
    s = BRepBuilderAPI_Transform(s, m, True).Shape()
    BRepMesh_IncrementalMesh(s, 0.02, False, 0.2, True)
    w = StlAPI_Writer(); w.ASCIIMode = False; w.Write(s, os.path.join(OUT, name + '.stl'))
    print(name, os.path.getsize(os.path.join(OUT, name + '.stl')) // 1024, 'kB stl')

if __name__ == '__main__':
    export(lid, 'systemair-rs485-lid', flip=True)     # ceiling on the bed, no supports
    export(base, 'systemair-rs485-base', flip=False)  # flat side on the bed
    print('outside %.1f x %.1f x %.1f mm' % (CX1 - CX0 + 2 * WALL, CY1 - CY0 + 2 * WALL, Z_TOP - Z_BOT))
