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
N 260 120 290 120 {lab=GN1}
N 260 150 290 150 {lab=GN2}
N 260 180 290 180 {lab=GP1}
N 1120 660 1130 660 {lab=VDDA}
N 1110 920 1110 940 {lab=SN2}
N 1110 900 1110 920 {lab=SN2}
N 1110 920 1140 920 {lab=SN2}
N 1120 980 1130 980 {lab=VSSA}
N 1120 880 1130 880 {lab=VSSA}
N 1120 760 1130 760 {lab=VDDA}
N 1110 1000 1110 1020 {lab=SN1}
N 1110 720 1110 740 {lab=SP2}
N 1110 700 1110 720 {lab=SP2}
N 1110 720 1140 720 {lab=SP2}
N 1110 620 1110 640 {lab=SP1}
N 1050 670 1070 670 {lab=GP1}
N 1050 970 1070 970 {lab=GN1}
N 260 210 290 210 {lab=GP2}
N 1050 870 1070 870 {lab=GN2}
N 1050 770 1070 770 {lab=GP2}
N 1110 800 1110 820 {lab=O}
N 1110 820 1110 840 {lab=O}
N 1110 820 1160 820 {lab=O}
N 260 90 290 90 {lab=VDDA,VSSA}
N 1930 150 1950 150 {lab=O}
N 1930 120 1950 120 {lab=SP2}
N 1930 90 1950 90 {lab=SP1}
N 1930 180 1950 180 {lab=SN2}
N 1930 210 1950 210 {lab=SN1}
C {custom_devs/lab1_pin.sym} 290 120 0 1 {\{name=g1 lab=GN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 290 150 0 1 {\{name=g2 lab=GN2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 290 180 0 1 {\{name=g3 lab=GP1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 660 0 1 {\{name=g4 lab=VDDA pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 920 0 1 {\{name=g5 lab=SN2 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 980 0 1 {\{name=g6 lab=VSSA pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 880 0 1 {\{name=g7 lab=VSSA pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 760 0 1 {\{name=g8 lab=VDDA pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 1020 0 1 {\{name=g9 lab=SN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1140 720 0 1 {\{name=g10 lab=SP2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 620 0 1 {\{name=g11 lab=SP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 670 0 0 {\{name=g12 lab=GP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 970 0 0 {\{name=g13 lab=GN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 290 210 0 1 {\{name=g14 lab=GP2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 870 0 0 {\{name=g15 lab=GN2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 770 0 0 {\{name=g16 lab=GP2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 820 0 1 {\{name=g17 lab=O pinnumber=1}
C {custom_devs/lab_pin2.sym} 290 90 0 1 {\{name=g18 lab=VDDA,VSSA pinnumber=1}
C {custom_devs/lab1_pin.sym} 1930 150 0 0 {\{name=g19 lab=O pinnumber=1}
C {custom_devs/lab1_pin.sym} 1930 120 0 0 {\{name=g20 lab=SP2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1930 90 0 0 {\{name=g21 lab=SP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1930 180 0 0 {\{name=g22 lab=SN2 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1930 210 0 0 {\{name=g23 lab=SN1 pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 260 120 0 0 {\{name=g24 lab=GN1 pinnumber=0}
C {devices/ipin.sym} 260 150 0 0 {\{name=g25 lab=GN2 pinnumber=0}
C {devices/ipin.sym} 260 180 0 0 {\{name=g26 lab=GP1 pinnumber=0}
C {spice/sym/NMOS.sym} 1070 840 0 0 {name=MN2 MODEL=NMOS spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 1070 740 0 0 {name=MP2 MODEL=PMOS spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/PMOS.sym} 1070 640 0 0 {name=MP1 MODEL=PMOS spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/NMOS.sym} 1070 940 0 0 {name=MN1 MODEL=NMOS spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {devices/ipin.sym} 260 210 0 0 {\{name=g27 lab=GP2 pinnumber=0}
C {devices/ipin.sym} 260 90 0 0 {\{name=g28 lab=VDDA,VSSA pinnumber=0}
C {devices/iopin.sym} 1950 150 0 0 {\{name=g29 lab=O pinnumber=1}
C {devices/iopin.sym} 1950 120 0 0 {\{name=g30 lab=SP2 pinnumber=1}
C {devices/iopin.sym} 1950 90 0 0 {\{name=g31 lab=SP1 pinnumber=1}
C {devices/iopin.sym} 1950 180 0 0 {\{name=g32 lab=SN2 pinnumber=1}
C {devices/iopin.sym} 1950 210 0 0 {\{name=g33 lab=SN1 pinnumber=1}
