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
N 1020 960 1030 960 {lab=B}
C {custom_devs/lab1_pin.sym} 1020 960 0 0 {name=g1 lab=B pinnumber=1}
N 1140 960 1150 960 {lab=A}
C {custom_devs/lab_wire2.sym} 1140 960 0 0 {name=g2 lab=A pinnumber=1}
N 1190 690 1190 670 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1190 670 0 1 {name=g3 lab=VDD pinnumber=1}
N 1140 720 1150 720 {lab=A}
C {custom_devs/lab1_pin.sym} 1140 720 0 0 {name=g4 lab=A pinnumber=1}
N 1020 1040 1030 1040 {lab=C}
C {custom_devs/lab1_pin.sym} 1020 1040 0 0 {name=g5 lab=C pinnumber=1}
N 1190 930 1190 910 {lab=OUT}
N 1190 910 1190 870 {lab=OUT}
N 1070 930 1070 910 {lab=OUT}
N 1070 910 1070 870 {lab=OUT}
N 1070 910 1190 910 {lab=OUT}
N 1190 910 1210 910 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1210 910 0 1 {name=g6 lab=OUT pinnumber=1}
N 1140 840 1150 840 {lab=C}
C {custom_devs/lab_wire2.sym} 1140 840 0 0 {name=g7 lab=C pinnumber=1}
N 1200 710 1210 710 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1210 710 0 1 {name=g8 lab=VDD pinnumber=1}
N 1200 830 1210 830 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1210 830 0 1 {name=g9 lab=VDD pinnumber=1}
N 1080 970 1090 970 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1090 970 0 1 {name=g10 lab=VSS pinnumber=1}
N 1080 1050 1090 1050 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1090 1050 0 1 {name=g11 lab=VSS pinnumber=1}
N 1200 970 1210 970 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1210 970 0 1 {name=g12 lab=VSS pinnumber=1}
N 860 760 880 760 {lab=C}
C {custom_devs/lab1_pin.sym} 880 760 0 1 {name=g13 lab=C pinnumber=1}
N 860 670 880 670 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 880 670 0 1 {name=g14 lab=VDD,VSS pinnumber=1}
N 860 730 880 730 {lab=B}
C {custom_devs/lab1_pin.sym} 880 730 0 1 {name=g15 lab=B pinnumber=1}
N 860 700 880 700 {lab=A}
C {custom_devs/lab1_pin.sym} 880 700 0 1 {name=g16 lab=A pinnumber=1}
N 840 810 860 810 {lab=OUT}
C {custom_devs/lab1_pin.sym} 840 810 0 0 {name=g17 lab=OUT pinnumber=1}
N 1070 1010 1070 990 {lab=N371}
C {custom_devs/lab1_pin.sym} 1070 1000 0 1 {name=g18 lab=N371 pinnumber=1}
N 1190 1010 1190 990 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1190 1010 0 1 {name=g19 lab=VSS pinnumber=1}
N 1080 830 1090 830 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1090 830 0 1 {name=g20 lab=VDD pinnumber=1}
N 1020 840 1030 840 {lab=B}
C {custom_devs/lab1_pin.sym} 1020 840 0 0 {name=g21 lab=B pinnumber=1}
N 1070 1090 1070 1070 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1070 1090 0 1 {name=g22 lab=VSS pinnumber=1}
N 1190 810 1190 790 {lab=N400}
N 1070 810 1070 790 {lab=N400}
N 1070 790 1190 790 {lab=N400}
N 1190 790 1190 750 {lab=N400}
C {custom_devs/lab1_pin.sym} 1190 800 0 1 {name=g23 lab=N400 pinnumber=1}
C {custom_devs/title.sym} 930 590 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/PMOS.sym} 1150 690 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=2}
C {spice/sym/PMOS.sym} 1150 810 0 0 {name=MP3 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=2}
C {spice/sym/NMOS.sym} 1030 930 0 0 {name=MN2 spiceprefix=N LN1='F1*1.0' WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2}
C {spice/sym/NMOS.sym} 1030 1010 0 0 {name=MN3 spiceprefix=N LN1='F1*1.0' WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2}
C {spice/sym/NMOS.sym} 1150 930 0 0 {name=MN1 spiceprefix=N LN1='F1*1.0' WN1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=2}
C {custom_devs/ipin.sym} 860 760 0 0 {name=g24 lab=C pinnumber=0}
C {custom_devs/ipin.sym} 860 670 0 0 {name=g25 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 860 700 0 0 {name=g26 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 860 730 0 0 {name=g27 lab=B pinnumber=0}
C {custom_devs/opin.sym} 860 810 0 0 {name=g28 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 1030 810 0 0 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*16' AD='F1*J1*16' AS='F1*J1*16' PD='J1*2+F1*16' PS='J1*2+F1*16' NF=2}
