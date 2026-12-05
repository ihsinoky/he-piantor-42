import sys
import pcbnew as p
from xcheck import XCheck
MM = 1e6
SRC, OUT, NET, X, Y = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
b = p.LoadBoard(SRC)
xc = XCheck(b)
viol = xc.check(NET, [], [(X, Y)], margin=0.001)
print("via xcheck:", viol if viol else "clean")
if viol: sys.exit(1)
nv = p.PCB_VIA(b)
nv.SetPosition(p.VECTOR2I(int(round(X * MM)), int(round(Y * MM))))
nv.SetWidth(int(0.6 * MM)); nv.SetDrill(int(0.3 * MM))
nv.SetLayerPair(p.F_Cu, p.B_Cu); nv.SetNet(b.FindNet(NET))
b.Add(nv)
zf = p.ZONE_FILLER(b); zf.Fill(b.Zones())
p.SaveBoard(OUT, b)
print("saved", OUT)
