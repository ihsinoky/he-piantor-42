if not matrix:
    Path(name+'.kicad_dru').write_text("""(version 1)
(rule "D-069 exposed mating edge"
  (condition "A.memberOfFootprint('JINT_L') || B.memberOfFootprint('JINT_L')")
  (constraint edge_clearance (min -0.001mm)))
""")
    for i in range(1,15):
        y=pads['JINT_L',i][1]
        d=0.635 if i%2 else 0.635
        if i%2:
            line('JINT_L',i,(14,y),(13.365,y-d),('JIDC',i))
        else:
            line('JINT_L',i,(14,y),(13.365,y-d),(9.23,y-d),('JIDC',i),w=.22)
else:
    for i,x in enumerate([9,7.4,5.8],1):
        y=pads['JX',i][1]
        end=8-i*2
        tx=idc[end-1][0]
        line('JX',i,(x-1,y),(x,y+1),(x,20),(tx,20+tx-x),('JIDC',end))
    for c in 'ABC':
        r='JP_EN'+c
        for j in [1,3,5]:line(r,j,(r,j+1),layer='B' if j==5 and c=='C' else 'F')
    line('JP_ENB',6,('JP_ENA',5))
    line('JP_ENA',6,('JP_ENC',5))
    line('JP_ENC',6,(16.58,17.7),(14.5,19.78),('JIDC',8))
    line('JX',11,(17.97,9.35),(17.97,6.81),(15.31,6.81),('JP_ENB',4),layer='B')
    line('JX',10,(17.97,11.89),(15.31,11.89),('JP_ENA',4),layer='B')
    line('JX',4,(7.81,14.43),(12.77,14.43),('JP_ENC',4),layer='B')
    line('JX',11,(21.86,8),('RB',1))
    line('JX',10,(21.86,10.54),('RA',1))
    line('JP_ENC',4,(15.31,14.43),(21.15,14.43),('RC',1))
    line('JX',7,(10,24.24),(16.89,24.24),('JIDC',12),layer='B')
    line('JX',8,(17.04,20.44),('JIDC',10))
    line('JX',9,(17.97,16.97),(17.97,18.5),(15.77,20.7),(15.77,29.8),('JIDC',9))
    line('JP_PWR',1,(21.5,18.5),(21.5,24),(22.12,24.62),('JIDC',14),w=.4)
    line('JP_PWR',2,('JOUT',1),w=.4)
