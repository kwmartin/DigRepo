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
N 1100 990 1100 950 {lab=N193}
C {custom_devs/lab1_pin.sym} 1100 970 0 1 {name=g1 lab=N193 pinnumber=1}
N 1050 920 1060 920 {lab=A}
C {custom_devs/lab1_pin.sym} 1050 920 0 0 {name=g2 lab=A pinnumber=1}
N 1220 920 1230 920 {lab=C}
C {custom_devs/lab1_pin.sym} 1220 920 0 0 {name=g3 lab=C pinnumber=1}
N 1100 650 1100 630 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1100 630 0 1 {name=g4 lab=VDD pinnumber=1}
N 1270 770 1270 750 {lab=N198}
N 1270 750 1270 710 {lab=N198}
N 1100 750 1270 750 {lab=N198}
N 1100 750 1100 710 {lab=N198}
C {custom_devs/lab1_pin.sym} 1270 760 0 1 {name=g5 lab=N198 pinnumber=1}
N 1050 680 1060 680 {lab=A}
C {custom_devs/lab1_pin.sym} 1050 680 0 0 {name=g6 lab=A pinnumber=1}
N 1270 650 1270 630 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1270 630 0 1 {name=g7 lab=VDD pinnumber=1}
N 1220 680 1230 680 {lab=B}
C {custom_devs/lab1_pin.sym} 1220 680 0 0 {name=g8 lab=B pinnumber=1}
N 1050 1020 1060 1020 {lab=B}
C {custom_devs/lab1_pin.sym} 1050 1020 0 0 {name=g9 lab=B pinnumber=1}
N 1270 870 1290 870 {lab=OUT}
N 1270 870 1270 830 {lab=OUT}
N 1100 890 1100 870 {lab=OUT}
N 1100 870 1270 870 {lab=OUT}
N 1270 890 1270 870 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1290 870 0 1 {name=g10 lab=OUT pinnumber=1}
N 1270 970 1270 950 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1270 970 0 1 {name=g11 lab=VSS pinnumber=1}
N 1100 1070 1100 1050 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1100 1070 0 1 {name=g12 lab=VSS pinnumber=1}
N 1220 800 1230 800 {lab=C}
C {custom_devs/lab1_pin.sym} 1220 800 0 0 {name=g13 lab=C pinnumber=1}
N 890 690 910 690 {lab=B}
C {custom_devs/lab1_pin.sym} 910 690 0 1 {name=g14 lab=B pinnumber=1}
N 890 630 910 630 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 630 0 1 {name=g15 lab=VDD,VSS pinnumber=1}
N 890 720 910 720 {lab=C}
C {custom_devs/lab1_pin.sym} 910 720 0 1 {name=g16 lab=C pinnumber=1}
N 890 660 910 660 {lab=A}
C {custom_devs/lab1_pin.sym} 910 660 0 1 {name=g17 lab=A pinnumber=1}
N 880 770 890 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 880 770 0 0 {name=g18 lab=OUT pinnumber=1}
N 1110 670 1120 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1120 670 0 1 {name=g19 lab=VDD pinnumber=1}
N 1280 670 1290 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1290 670 0 1 {name=g20 lab=VDD pinnumber=1}
N 1280 790 1290 790 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1290 790 0 1 {name=g21 lab=VDD pinnumber=1}
N 1110 930 1120 930 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1120 930 0 1 {name=g22 lab=VSS pinnumber=1}
N 1110 1030 1120 1030 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1120 1030 0 1 {name=g23 lab=VSS pinnumber=1}
N 1280 930 1290 930 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1290 930 0 1 {name=g24 lab=VSS pinnumber=1}
C {custom_devs/title.sym} 960 550 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 890 690 0 0 {name=g25 lab=B pinnumber=0}
C {custom_devs/ipin.sym} 890 720 0 0 {name=g26 lab=C pinnumber=0}
C {custom_devs/ipin.sym} 890 630 0 0 {name=g27 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 890 660 0 0 {name=g28 lab=A pinnumber=0}
C {custom_devs/opin.sym} 890 770 0 0 {name=g29 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 1230 650 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=4}
C {spice/sym/PMOS.sym} 1060 650 0 0 {name=MP1 spiceprefix=N NF=4 WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' LP1='F1*1.0'}
C {spice/sym/PMOS.sym} 1230 770 0 0 {name=MP3 spiceprefix=N NF=4 WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' LP1='F1*1.0'}
C {spice/sym/NMOS.sym} 1060 990 0 0 {name=MN1 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=4 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1060 890 0 0 {name=MN2 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=4 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1230 890 0 0 {name=MN3 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=4 LN1='F1*1.0'}
