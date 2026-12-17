"""Independent sheet model. Run from repository root with KiCad 9 Python."""
import pcbnew as p, numpy as np, sys
from PIL import Image, ImageDraw
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
step=float(sys.argv[1])
rho=1.72e-8
layers=[p.F_Cu,p.B_Cu]
def paint(shape,draw):
    for i in range(shape.OutlineCount()):
        for h in range(-1,shape.HoleCount(i)):
            ring=shape.Outline(i) if h<0 else shape.Hole(i,h)
            pts=[tuple(np.rint((np.array([v.x,v.y])/1e6-origin)*4/step).astype(int)) for v in (ring.CPoint(j) for j in range(ring.PointCount()))]
            if len(pts)>2: draw.polygon(pts,int(h<0))
def solve(net,refs,loads):
    masks=[]
    links=[]
    items=[t for t in [*b.GetTracks(),*b.GetPads()] if t.GetNetname()==net]
    for t in items:
        d=t.GetDrillValue() if isinstance(t,p.PCB_VIA) else t.GetDrillSizeX() if isinstance(t,p.PAD) else 0
        if d: links.append((t,np.pi*d*1e-9*25e-6/(rho*thick)))
    for layer in layers:
        im=Image.new('1',(4*w,4*h))
        draw=ImageDraw.Draw(im)
        for z in b.Zones():
            if z.GetNetname()==net and z.IsOnLayer(layer): paint(z.GetFilledPolysList(layer),draw)
        for t in items:
            if t.IsOnLayer(layer):
                poly=p.SHAPE_POLY_SET()
                t.TransformShapeToPolygon(poly,layer,0,5000,p.ERROR_INSIDE)
                paint(poly,draw)
        masks.append(np.asarray(im)[2::4,2::4])
    mask=np.array(masks)
    idx=np.full(mask.shape,-1,int)
    n=mask.sum()
    idx[mask]=np.arange(n)
    def pos(t):
        v=t.GetPosition()
        x,y=((np.array([v.x,v.y])/1e6-origin)/step).astype(int)
        return idx[:,y,x]
    edges=[]
    for axis in (1,2):
        a,c=np.moveaxis(idx,axis,0)[:-1],np.moveaxis(idx,axis,0)[1:]
        ok=(a>=0)&(c>=0)
        edges.append((a[ok],c[ok],np.full(ok.sum(),35e-6/rho)))
    for t,g in links:
        a,c=pos(t)
        assert min(a,c)>=0
        edges.append(([a],[c],[g]))
    a,c,g=map(np.concatenate,zip(*edges))
    adj=sp.coo_matrix((g,(a,c)),shape=(n,n)).tocsr()
    adj=adj+adj.T
    labels=sp.csgraph.connected_components(adj)[1]
    def node(name):
        t=pads[name]
        assert t.GetNetname()==net
        k=pos(t)[int(not t.IsOnLayer(layers[0]))]
        assert k>=0
        return k
    fixed=[node(r) for r in refs]
    sinks=[node(r) for r in loads]
    free=np.isin(labels,labels[fixed])
    assert free[sinks].all(),net
    free[fixed]=False
    print("matrix",free.sum())
    mat=sp.csgraph.laplacian(adj).tocsr()[free][:,free]
    v=np.zeros(n)
    v[sinks]=127/len(sinks)
    v[free]=spsolve(mat,v[free],permc_spec='COLAMD')
    print(net,len(links),'links',loads[np.argmax(v[sinks])],max(v[sinks]),'mV')
    return v[sinks]
for line in open('.integ-runtime/current.sha'):
    path=line.split()[1]
    print(path,step)
    b=p.LoadBoard(path)
    thick=b.GetDesignSettings().GetBoardThickness()*1e-9
    box=b.GetBoardEdgesBoundingBox()
    origin=np.array([box.GetX(),box.GetY()])/1e6-1
    w,h=np.ceil((np.array([box.GetWidth(),box.GetHeight()])/1e6+2)/step).astype(int)
    pads={t.GetParentFootprint().GetReference()+'.'+t.GetNumber():t for t in b.GetPads()}
    if 'pwr' in path:
        print('loop',sum(solve(net,[src],[dst])[0] for net,src,dst in [('PACK_POS_RAW','BT3.1','F1.1'),('PACK_POS_FUSED','F1.2','J2.1'),('VBAT_OUT','J2.2','J1.1'),('PACK_NEG','BT1.1','J1.2')]))
    else:
        sensors=sorted({r.split('.')[0] for r in pads if r.startswith('U_H')})
        assert len(sensors)==21
        f=solve('HALL_3V3',['JINT.14'],[r+'.1' for r in sensors])
        r=solve('GND',['JINT.'+str(i) for i in (1,3,5,7,11,13)],[s+'.2' for s in sensors])
        print('loop',sensors[np.argmax(f+r)],max(f+r))
