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
N 1270 970 1270 950 {lab=N193}
N 1100 950 1270 950 {lab=N193}
N 1100 970 1100 950 {lab=N193}
N 1100 950 1100 930 {lab=N193}
C {custom_devs/lab1_pin.sym} 1270 960 0 1 {name=g1 lab=N193 pinnumber=1}
N 1050 900 1060 900 {lab=A}
C {custom_devs/lab1_pin.sym} 1050 900 0 0 {name=g2 lab=A pinnumber=1}
N 1100 750 1100 730 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1100 730 0 1 {name=g3 lab=VDD pinnumber=1}
N 1270 850 1270 810 {lab=OUT}
N 1270 850 1290 850 {lab=OUT}
N 1100 850 1270 850 {lab=OUT}
N 1100 870 1100 850 {lab=OUT}
N 1100 850 1100 810 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1290 850 0 1 {name=g4 lab=OUT pinnumber=1}
N 1050 780 1060 780 {lab=A}
C {custom_devs/lab1_pin.sym} 1050 780 0 0 {name=g5 lab=A pinnumber=1}
N 1270 670 1270 650 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1270 650 0 1 {name=g6 lab=VDD pinnumber=1}
N 1220 700 1230 700 {lab=B}
C {custom_devs/lab1_pin.sym} 1220 700 0 0 {name=g7 lab=B pinnumber=1}
N 1050 1000 1060 1000 {lab=B}
C {custom_devs/lab1_pin.sym} 1050 1000 0 0 {name=g8 lab=B pinnumber=1}
N 1100 1050 1100 1030 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1100 1050 0 1 {name=g9 lab=VSS pinnumber=1}
N 1220 780 1230 780 {lab=C}
C {custom_devs/lab1_pin.sym} 1220 780 0 0 {name=g10 lab=C pinnumber=1}
N 890 710 910 710 {lab=B}
C {custom_devs/lab1_pin.sym} 910 710 0 1 {name=g11 lab=B pinnumber=1}
N 890 650 910 650 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 910 650 0 1 {name=g12 lab=VDD,VSS pinnumber=1}
N 890 740 910 740 {lab=C}
C {custom_devs/lab1_pin.sym} 910 740 0 1 {name=g13 lab=C pinnumber=1}
N 890 680 910 680 {lab=A}
C {custom_devs/lab1_pin.sym} 910 680 0 1 {name=g14 lab=A pinnumber=1}
N 880 770 890 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 880 770 0 0 {name=g15 lab=OUT pinnumber=1}
N 1110 770 1120 770 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1120 770 0 1 {name=g16 lab=VDD pinnumber=1}
N 1280 690 1290 690 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1290 690 0 1 {name=g17 lab=VDD pinnumber=1}
N 1280 770 1290 770 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1290 770 0 1 {name=g18 lab=VDD pinnumber=1}
N 1110 910 1120 910 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1120 910 0 1 {name=g19 lab=VSS pinnumber=1}
N 1110 1010 1120 1010 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1120 1010 0 1 {name=g20 lab=VSS pinnumber=1}
N 1280 1010 1290 1010 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1290 1010 0 1 {name=g21 lab=VSS pinnumber=1}
N 1270 1050 1270 1030 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1270 1050 0 1 {name=g22 lab=VSS pinnumber=1}
N 1220 1000 1230 1000 {lab=C}
C {custom_devs/lab1_pin.sym} 1220 1000 0 0 {name=g23 lab=C pinnumber=1}
N 1270 750 1270 730 {lab=N301}
C {custom_devs/lab1_pin.sym} 1270 740 0 1 {name=g24 lab=N301 pinnumber=1}
C {custom_devs/title.sym} 960 570 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 890 710 0 0 {name=g25 lab=B pinnumber=0}
C {custom_devs/ipin.sym} 890 740 0 0 {name=g26 lab=C pinnumber=0}
C {custom_devs/ipin.sym} 890 650 0 0 {name=g27 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 890 680 0 0 {name=g28 lab=A pinnumber=0}
C {custom_devs/opin.sym} 890 770 0 0 {name=g29 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 1230 670 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=2}
C {spice/sym/PMOS.sym} 1060 750 0 0 {name=MP1 spiceprefix=N NF=2 WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' LP1='F1*1.0'}
C {spice/sym/PMOS.sym} 1230 750 0 0 {name=MP3 spiceprefix=N NF=2 WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' LP1='F1*1.0'}
C {spice/sym/NMOS.sym} 1060 970 0 0 {name=MN1 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1060 870 0 0 {name=MN2 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1230 970 0 0 {name=MN3 spiceprefix=N WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2 LN1='F1*1.0'}
