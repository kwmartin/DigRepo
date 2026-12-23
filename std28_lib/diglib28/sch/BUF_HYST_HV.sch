v {xschem version=3.4.8RC file_version=1.3
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
F {}
E {}
N 1200 740 1210 740 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1210 740 0 0 {name=g1 lab=VDDH pinnumber=1}
N 1200 920 1210 920 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1210 920 0 0 {name=g2 lab=VSS pinnumber=1}
N 1190 720 1190 700 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1190 700 0 1 {name=g3 lab=VDDH pinnumber=1}
N 1190 980 1190 940 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1190 980 0 1 {name=g4 lab=VSS pinnumber=1}
N 1020 980 1020 940 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1020 980 0 1 {name=g5 lab=VSS pinnumber=1}
N 1020 720 1020 700 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1020 700 0 1 {name=g6 lab=VDDH pinnumber=1}
N 1030 920 1040 920 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1040 920 0 1 {name=g7 lab=VSS pinnumber=1}
N 1030 740 1040 740 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1040 740 0 1 {name=g8 lab=VDDH pinnumber=1}
N 680 500 700 500 {lab=VDDH,VDD,VSS}
C {custom_devs/lab_pin2.sym} 700 500 0 1 {name=g9 lab=VDDH,VDD,VSS pinnumber=1}
N 680 530 700 530 {lab=IN}
C {custom_devs/lab1_pin.sym} 700 530 0 1 {name=g10 lab=IN pinnumber=1}
N 660 560 680 560 {lab=OUT}
C {custom_devs/lab1_pin.sym} 660 560 0 0 {name=g11 lab=OUT pinnumber=1}
N 1090 1000 1090 910 {lab=N1439}
N 1090 750 1090 670 {lab=N1439}
N 1090 750 1150 750 {lab=N1439}
N 1090 840 1090 750 {lab=N1439}
N 1020 880 1020 840 {lab=N1439}
N 1020 840 1020 780 {lab=N1439}
N 1020 840 1090 840 {lab=N1439}
N 1090 910 1090 840 {lab=N1439}
N 1090 910 1150 910 {lab=N1439}
C {custom_devs/lab_wire2.sym} 1110 910 0 0 {name=g12 lab=N1439 pinnumber=1}
N 1190 840 1190 780 {lab=OUTN}
N 1190 880 1190 840 {lab=OUTN}
N 1190 840 1240 840 {lab=OUTN}
N 1130 640 1240 640 {lab=OUTN}
N 1240 840 1240 640 {lab=OUTN}
N 1240 1030 1240 840 {lab=OUTN}
N 1130 1030 1240 1030 {lab=OUTN}
N 1240 840 1390 840 {lab=OUTN}
C {custom_devs/lab1_pin.sym} 1190 820 0 1 {name=g13 lab=OUTN pinnumber=1}
N 1100 540 1110 540 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1110 540 0 1 {name=g14 lab=VDDH pinnumber=1}
N 1090 520 1090 500 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1090 500 0 1 {name=g15 lab=VDDH pinnumber=1}
N 1070 630 1080 630 {lab=VDDH}
C {custom_devs/lab_pin2.sym} 1070 630 0 0 {name=g16 lab=VDDH pinnumber=1}
N 1090 610 1090 580 {lab=N1448}
C {custom_devs/lab1_pin.sym} 1090 595 0 1 {name=g17 lab=N1448 pinnumber=1}
N 1100 1140 1110 1140 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1110 1140 0 1 {name=g18 lab=VSS pinnumber=1}
N 1090 1200 1090 1160 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1090 1200 0 1 {name=g19 lab=VSS pinnumber=1}
N 1090 1100 1090 1060 {lab=N1457}
C {custom_devs/lab1_pin.sym} 1090 1110 0 1 {name=g20 lab=N1457 pinnumber=1}
N 1070 1040 1080 1040 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1070 1040 0 0 {name=g21 lab=VSS pinnumber=1}
N 1380 860 1390 860 {lab=VDDH,VDD,VSS}
C {custom_devs/lab_pin2.sym} 1380 860 0 0 {name=g22 lab=VDDH,VDD,VSS pinnumber=1}
N 1450 840 1470 840 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1470 840 0 1 {name=g23 lab=OUT pinnumber=1}
N 900 840 920 840 {lab=IN}
N 920 910 920 840 {lab=IN}
N 920 1130 1050 1130 {lab=IN}
N 920 1130 920 910 {lab=IN}
N 920 910 980 910 {lab=IN}
N 920 840 920 750 {lab=IN}
N 920 750 980 750 {lab=IN}
N 920 750 920 550 {lab=IN}
N 920 550 1050 550 {lab=IN}
C {custom_devs/lab1_pin.sym} 900 840 0 0 {name=g24 lab=IN pinnumber=1}
C {devices/title.sym} 700 420 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/PMOS_IO.sym} 1150 720 0 0 {name=MP4 spiceprefix=N LP2='F2*1.0' WP2='F2*16' AD='F2*J2*16' AS='F2*J2*16' PD='J2*2+F2*16' PS='J2*2+F2*16' NF=2}
C {spice/sym/NMOS_IO.sym} 1150 880 0 0 {name=MN4 spiceprefix=N LN2='F2*1.0' WN2='F2*8' AD='F2*J2*8' AS='F2*J2*8' PD='J2*2+F2*8' PS='J2*2+F2*8' NF=2}
C {spice/sym/NMOS_IO.sym} 980 880 0 0 {name=MN1 spiceprefix=N LN2='F2*1.0' WN2='F2*8' AD='F2*J2*8' AS='F2*J2*8' PD='J2*2+F2*8' PS='J2*2+F2*8' NF=1}
C {devices/ipin.sym} 680 530 0 0 {name=g25 lab=IN pinnumber=0}
C {devices/ipin.sym} 680 500 0 0 {name=g26 lab=VDDH,VDD,VSS pinnumber=0}
C {devices/opin.sym} 680 560 0 0 {name=g27 lab=OUT pinnumber=1}
C {spice/sym/PMOS_IO.sym} 980 720 0 0 {name=MP1 spiceprefix=N LP2='F2*1.0' WP2='F2*16' AD='F2*J2*16' AS='F2*J2*16' PD='J2*2+F2*16' PS='J2*2+F2*16' NF=1}
C {spice/sym/PMOS_IO.sym} 1050 520 0 0 {name=MP2 spiceprefix=N LP2='F2*1.0' WP2='F2*8' AD='F2*J2*8' AS='F2*J2*8' PD='J2*2+F2*8' PS='J2*2+F2*8' NF=1}
C {spice/sym/PMOS_IO.sym} 1130 610 0 1 {name=MP3 spiceprefix=N LP2='F2*1.0' WP2='F2*8' AD='F2*J2*8' AS='F2*J2*8' PD='J2*2+F2*8' PS='J2*2+F2*8' NF=1}
C {spice/sym/NMOS_IO.sym} 1050 1100 0 0 {name=MN2 spiceprefix=N LN2='F2*1.0' WN2='F2*4' AD='F2*J2*4' AS='F2*J2*4' PD='J2*2+F2*4' PS='J2*2+F2*4' NF=1}
C {spice/sym/NMOS_IO.sym} 1130 1000 0 1 {name=MN3 spiceprefix=N LN2='F2*1.0' WN2='F2*4' AD='F2*J2*4' AS='F2*J2*4' PD='J2*2+F2*4' PS='J2*2+F2*4' NF=1}
C {km_lib/sym/KM_HV2LV.sym} 1390 810 0 0 {name=INV_1 spiceprefix=X}
N 1090 1070 1090 1110 {lab=N1457}
