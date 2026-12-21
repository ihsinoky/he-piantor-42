from pathlib import Path
import os,uuid,json,pcbnew as p
def uid(s):return str(uuid.uuid5(uuid.NAMESPACE_URL,name+s))
def font(s=1):return f'(effects(font(size {s} {s})(thickness 0.15)))'
bus='GND MUX_OUT_C GND MUX_OUT_B GND MUX_OUT_A GND MUX_EN0 MUX_A2 MUX_A1 GND MUX_A0 GND HALL_3V3'.split()
def component(ref,val,fp,nets,coords,sx,sy,kind='th'):
    lib='Link:'+fp
    n=len(nets)
    x,y=coords[0]
    tag=uid(ref)
    foot=f'(footprint "{lib}" (layer "F.Cu")(at {x} {y})(property "Reference" "{ref}" (at 0 -2)(layer "F.SilkS")(hide yes){font()})(property "Value" "{val}" (at 0 2)(layer "F.Fab")(hide yes){font()})(attr {"through_hole" if kind=="th" else "smd"})'
    pins=''
    inst=f'(symbol(lib_id "{lib}")(at {sx} {sy} 0)(unit 1)(in_bom yes)(on_board yes)(uuid "{tag}")'
    props=''
    for j,(key,v) in enumerate(zip(['Reference','Value','Footprint'],[ref,val,lib])):
        t=f'(property "{key}" "{v}" (at @ # 0){font() if j<2 else "(effects(font(size 1 1))(hide yes))"})'
        inst+=t.replace('@',str(sx)).replace('#',str(sy-5.08+j*1.8))
        props+=t.replace(f'"Value" "{val}"',f'"Value" "{fp}"').replace('@','0').replace('#',str(5.08-j*1.8)).replace('"'+ref+'"','"'+('R' if ref.startswith('R') else 'J')+'"')
    for i,((a,b),net) in enumerate(zip(coords,nets),1):
        a,b=round(a,5),round(b,5)
        pads[ref,i]=(a,b,net)
        spec={'th':'thru_hole circle','r':'smd rect','lap':'smd rect'}[kind]
        size={'th':'1.6 1.6','r':'0.9 1','lap':'4.6 0.8'}[kind]
        layers={'th':'(drill 1)(layers "*.Cu" "*.Mask")','r':'(layers "F.Cu" "F.Mask" "F.Paste")','lap':'(layers "F.Cu" "F.Mask")'}[kind]
        if not net:net=f"unconnected-({ref}-Pad{i})"
        if net not in codes:codes[net]=len(codes)+1
        netcode=f'(net {codes[net]} "{net}")' if net else ''
        foot+=f'(pad "{i}" {spec}(at {a-x:.5f} {b-y:.5f})(size {size}){layers}{netcode}(pintype "passive"))'
        dy=(i-1)*2.54
        pins+=f'(pin passive line(at -7.62 {-dy} 0)(length 2.54)(name "~" {font()})(number "{i}" {font()}))'
        inst+=f'(pin "{i}" (uuid "{uid(ref+str(i))}"))'
        pt=f'{sx-7.62:.3f} {sy+dy:.3f}'
        sch.append(f'(global_label "{net}" (shape passive)(at {pt} 180)(effects(font(size 1 1))(justify right)))' if not net.startswith("unconnected-") else f'(no_connect(at {pt}))')
    if ref=='JIDC':
        # keyed opening on the odd side
        cx,cy=(a-x)/2,(b-y)/2
        def xy(u,v):
            return f'{cx+v:.4f} {cy-u:.4f}' if matrix else f'{cx-u:.4f} {cy-v:.4f}'
        path=[(-4.45,-2.25),(-4.45,-13.55),(4.45,-13.55),(4.45,13.55),(-4.45,13.55),(-4.45,2.25)]
        for l,r in zip(path,path[1:]):foot+=f'(fp_line(start {xy(*l)})(end {xy(*r)})(stroke(width 0.15)(type solid))(layer "F.SilkS"))'
    (pretty/(fp+'.kicad_mod')).write_text(foot.replace('"'+lib+'"','"'+fp+'"').replace(f'(at {x} {y})','').split('(attr')[0]+clean(foot[foot.index('(attr'):])+')')
    pcb.append(foot+f'(path "/{tag}"))')
    sch.append(inst+f'(instances(project "{name}"(path "/{root}"(reference "{ref}")(unit 1)))))')
    symbols[fp]=f'(symbol "{lib}"(pin_names(offset 1))(in_bom yes)(on_board yes){props}(symbol "{fp}_0_1"(rectangle(start -5.08 1.27)(end 5.08 {-dy-1.27})(stroke(width 0.254)(type default))(fill(type background))))(symbol "{fp}_1_1"{pins}))'
def clean(t):
    import re
    return re.sub(r'\(net \d+ "[^"]+"\)|\(pintype "passive"\)','',t)
def silk(x,y,s,h=.85):
    pcb.append(f'(gr_text "{s}"(at {x} {y})(layer "F.SilkS"){font(h)})')
def line(ref,i,*points,layer='F',w=.24):
    x,y,net=pads[ref,i]
    for point in points:
        if isinstance(point[0],str):
            a,b,z=pads[point]
            assert net==z
        else:a,b=point
        pcb.append(f'(segment(start {x} {y})(end {a} {b})(width {w})(layer "{layer}.Cu")(net {codes[net]}))')
        x,y=a,b
for matrix in [False,True]:
    name='matrix-adapter' if matrix else 'main-jint-breakout'
    W,H=(30,36) if matrix else (22,29)
    path=Path(os.environ['D'])/name
    path.mkdir(exist_ok=True)
    os.chdir(path)
    pretty=Path('Link.pretty')
    pretty.mkdir(exist_ok=True)
    root=uid('sheet')
    pcb=[];sch=[];symbols={};codes={};pads={}
    if matrix:
        component('JX','XIAO underside','XIAO', [bus[5],bus[3],bus[1],'EN_C',None,None,bus[11],bus[9],bus[8],'EN_A','EN_B',None,'GND',None],[(4,3+i*2.54) for i in range(7)]+[(19.24,3+i*2.54) for i in reversed(range(7))],50.8,25.4)
        for j,c in enumerate('BAC'):
            y=3+j*5.08
            component('JP_EN'+c,'EN '+c,'Select', ['GND']*2+['EN_'+c]*2+['MUX_EN0']*2,[(11.5+i//2*2.54,y+i%2*2.54) for i in range(6)],152.4,25.4+j*30.48)
            component('R'+c,'100k','R0603',['EN_'+c,'GND'],[(22.5,8+j*2.54),(24.2,8+j*2.54)],203.2,25.4+j*30.48,'r')
        component('JP_PWR','OPEN','Pair',['HALL_3V3','MODE2'],[(23,17),(25.54,17)],50.8,81.28)
        component('JOUT','MODE2','Output',['MODE2','GND'],[(25.54,20.5),(23,20.5)],101.6,81.28)
        idc=[(6.88+i//2*2.54,31.07-i%2*2.54) for i in range(14)]
        for x,t in [(11.5,'0'),(14.04,'EN'),(16.58,'IN')]:silk(x,1,t)
        for y,c in zip([4.27,9.35,14.43],'BAC'):silk(9.7,y,c)
        for v in [6.81,11.89]:pcb.append(f'(gr_line(start 9 {v})(end 17.8 {v})(stroke(width 0.16)(type default))(layer "F.SilkS"))')
        silk(12.5,20.6,"XIAO BELOW  /  EN x3");silk(4.5,35,"1");silk(24.5,35,"14")
        silk(2,3,'1');silk(5,31.07,'1');silk(24,5,'100k x3')
        silk(24.5,15,'JP_PWR');silk(21.25,20.5,'G');silk(27.25,20.5,'+')
        silk(14.5,22.98,"DEFAULT OPEN! MODE2 ONLY:",.8);silk(14.5,24.25,"REMOVE R_SHUNT ON MATRIX FIRST",.8)
        silk(14.5,35,'MATRIX   /   IDC14')
    else:
        component('JINT_L','OVERLAP14M','OVERLAP14M',bus,[(W-2.3,22.755-i*1.27) for i in range(14)],50.8,25.4,'lap')
        idc=[(10.5-i%2*2.54,22.12-i//2*2.54) for i in range(14)]
        silk(14.7,22.12,"1");silk(14.7,6.88,"14")
        silk(12.25,22.12,'1');silk(19.7,24.3,'1');silk(19.7,4.7,'14')
        silk(17.85,2,'MAIN L');silk(17.9,27,'4 mm LAP')
    component('JIDC','DC3-14P','IDC14',bus,idc,101.6,25.4)
    exec(Path(os.environ['R'],'adroutes.py').read_text())
    for layer in 'FB':
        pcb.append(f'(zone(net {codes["GND"]})(net_name "GND")(layer "{layer}.Cu")(hatch edge 0.5)(connect_pads yes(clearance 0.23))(min_thickness 0.2)(fill yes(thermal_gap 0.3)(thermal_bridge_width 0.3))(polygon(pts(xy 0 0)(xy {W} 0)(xy {W} {H})(xy 0 {H}))))')
    nets=''.join(f'(net {i} "{s}")' for s,i in codes.items())
    Path(name+'.kicad_sch').write_text(f'(kicad_sch(version 20250114)(generator "eeschema")(uuid "{root}")(paper "A4")(lib_symbols'+''.join(symbols.values())+')'+''.join(sch)+'(sheet_instances(path "/"(page "1"))))')
    Path('Link.kicad_sym').write_text('(kicad_symbol_lib(version 20241209)(generator "kicad_symbol_editor")'+''.join(symbols.values()).replace('(symbol "Link:', '(symbol "')+')')
    for lib,ext in [('sym','kicad_sym'),('fp','pretty')]:
        Path(lib+'-lib-table').write_text('('+lib+'_lib_table(version 7)(lib(name "Link")(type "KiCad")(uri "${KIPRJMOD}/Link.'+ext+'")(options "")(descr "")))')
    Path(name+'.kicad_pro').write_text(json.dumps(dict(board=dict(design_settings=dict(rules=dict(min_clearance=.2,min_track_width=.2,min_copper_edge_clearance=.3))),net_settings=dict(classes=[dict(name='Default',clearance=.2,track_width=.24,via_diameter=.65,via_drill=.3)],meta=dict(version=4))),indent=2))
    file=name+'.kicad_pcb'
    Path(file).write_text(f'(kicad_pcb(version 20241229)(generator "pcbnew")(general(thickness {1.6 if matrix else 1.2}))(layers(0 "F.Cu" signal)(2 "B.Cu" signal)(9 "F.Adhes" user)(11 "B.Adhes" user)(13 "F.Paste" user)(15 "B.Paste" user)(5 "F.SilkS" user)(7 "B.SilkS" user)(1 "F.Mask" user)(3 "B.Mask" user)(25 "Edge.Cuts" user)(35 "F.Fab" user)(37 "B.Fab" user)){nets}(gr_rect(start 0 0)(end {W} {H})(stroke(width 0.05)(type default))(fill no)(layer "Edge.Cuts"))'+''.join(pcb)+')')
    b=p.LoadBoard(file)
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(file,b)
