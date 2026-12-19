"""D-079 review geometry in assembly mm, awaiting fitted-part metrology."""
import math
import build123d as bd

# Signed offsets in the top view, clockwise from SE. Gauge before release.
KEYS = (45+35, 45-25, 45+135)

def radial(solid, angle=45):
    return solid.rotate(bd.Axis.Z, angle).moved(bd.Location((0,48,0)))

def key(box, angle, gap=0):
    return radial(box(19.65-gap,20.55+gap,-.4-gap,.4+gap,9.5,12.18+gap), angle)

# Qualification limits, not dimensions attributed to a fitted part.
# Free length between mouths stays fixed as the module stack varies.
FREE = 44.
MOUTH = 4.1
WIDTH = 7.
R = 2.
def loop(z):
    return ((z-3.2) + 3*math.pi + 13.5 + MOUTH - FREE)/2

def cable(box,z):
    """Rigid-zone gauges on both straight legs and exact circular bends."""
    u = loop(z)
    def strip(a,b,c,d):
        return box(a,b,-WIDTH/2,WIDTH/2,c,d)
    def arc(x,start,end):
        # Annular sectors extruded across the ribbon in local Y.
        def pt(r,t):
            return (x+r*math.cos(t),-WIDTH/2,3.2+r*math.sin(t))
        def curve(r,a,b):
            return bd.Edge.make_three_point_arc(pt(r,a),pt(r,(a+b)/2),pt(r,b))
        edges = [curve(2.1,start,end),bd.Edge.make_line(pt(2.1,end),pt(1.9,end)),
                 curve(1.9,end,start),bd.Edge.make_line(pt(1.9,start),pt(2.1,start))]
        return bd.Solid.extrude(bd.Face(bd.Wire(edges)),(0,WIDTH,0))
    parts = [strip(15.325,15.675,3.2,z),arc(13.5,0,-math.pi/2),
             strip(u,13.5,1.1,1.3),arc(u,-math.pi/2,-1.5*math.pi),
             strip(u,MOUTH,5.025,5.375)]
    return radial(parts[0].fuse(*parts))
