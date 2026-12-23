v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 250 130 280 130 {lab=GN1}
N 250 160 280 160 {lab=GP1}
N 1120 830 1130 830 {lab=VDDA}
N 1120 970 1130 970 {lab=VSSA}
N 1110 990 1110 1010 {lab=SN1}
N 1110 790 1110 810 {lab=SP1}
N 1110 870 1110 900 {lab=O}
N 1110 900 1160 900 {lab=O}
N 1110 900 1110 930 {lab=O}
N 1050 840 1070 840 {lab=GP1}
N 1050 960 1070 960 {lab=GN1}
N 250 90 280 90 {lab=VDDA,VSSA}
N 220 200 250 200 {lab=SP1}
N 220 230 250 230 {lab=SN1}
N 220 260 250 260 {lab=O}
C {custom_devs/lab1_pin.sym} 280 130 0 1 {\{name=g1 lab=GN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 160 0 1 {\{name=g2 lab=GP1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 830 0 1 {\{name=g3 lab=VDDA pinnumber=1}
C {custom_devs/lab_pin2.sym} 1130 970 0 1 {\{name=g4 lab=VSSA pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 1010 0 1 {\{name=g5 lab=SN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1110 790 0 1 {\{name=g6 lab=SP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1160 900 0 1 {\{name=g7 lab=O pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 840 0 0 {\{name=g8 lab=GP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 1050 960 0 0 {\{name=g9 lab=GN1 pinnumber=1}
C {custom_devs/lab_pin2.sym} 280 90 0 1 {\{name=g10 lab=VDDA,VSSA pinnumber=1}
C {custom_devs/lab1_pin.sym} 220 200 0 0 {\{name=g11 lab=SP1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 220 230 0 0 {\{name=g12 lab=SN1 pinnumber=1}
C {custom_devs/lab1_pin.sym} 220 260 0 0 {\{name=g13 lab=O pinnumber=1}
C {devices/title.sym} 700 100 0 0 {\{name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 250 130 0 0 {\{name=g14 lab=GN1 pinnumber=0}
C {devices/ipin.sym} 250 160 0 0 {\{name=g15 lab=GP1 pinnumber=0}
C {spice/sym/PMOS.sym} 1070 810 0 0 {name=MP1 MODEL=PMOS spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/NMOS.sym} 1070 930 0 0 {name=MN1 MODEL=NMOS spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {devices/ipin.sym} 250 90 0 0 {\{name=g16 lab=VDDA,VSSA pinnumber=0}
C {devices/iopin.sym} 250 200 0 0 {\{name=g17 lab=SP1 pinnumber=1}
C {devices/iopin.sym} 250 230 0 0 {\{name=g18 lab=SN1 pinnumber=1}
C {devices/iopin.sym} 250 260 0 0 {\{name=g19 lab=O pinnumber=1}
