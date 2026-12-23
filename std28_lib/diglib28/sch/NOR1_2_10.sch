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
N 1040 1000 1040 980 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1040 1000 0 1 {name=g1 lab=VSS pinnumber=1}
N 1040 780 1040 760 {lab=N1433}
C {custom_devs/lab1_pin.sym} 1040 770 0 1 {name=g2 lab=N1433 pinnumber=1}
N 1050 960 1060 960 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1060 960 0 1 {name=g3 lab=VSS pinnumber=1}
N 1050 800 1060 800 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1060 800 0 1 {name=g4 lab=VDD pinnumber=1}
N 910 920 910 880 {lab=OUT}
N 910 880 1040 880 {lab=OUT}
N 1040 880 1060 880 {lab=OUT}
N 1040 880 1040 840 {lab=OUT}
N 1040 920 1040 880 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1060 880 0 1 {name=g5 lab=OUT pinnumber=1}
N 980 810 1000 810 {lab=A}
C {custom_devs/lab1_pin.sym} 980 810 0 0 {name=g6 lab=A pinnumber=1}
N 1050 720 1060 720 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1060 720 0 1 {name=g7 lab=VDD pinnumber=1}
N 1040 700 1040 680 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1040 680 0 1 {name=g8 lab=VDD pinnumber=1}
N 920 960 930 960 {lab=VSS}
C {custom_devs/lab_pin2.sym} 930 960 0 0 {name=g9 lab=VSS pinnumber=1}
N 910 1000 910 980 {lab=VSS}
C {custom_devs/lab_pin2.sym} 910 1000 0 1 {name=g10 lab=VSS pinnumber=1}
N 980 730 1000 730 {lab=B}
C {custom_devs/lab1_pin.sym} 980 730 0 0 {name=g11 lab=B pinnumber=1}
N 850 950 870 950 {lab=A}
C {custom_devs/lab1_pin.sym} 850 950 0 0 {name=g12 lab=A pinnumber=1}
N 980 950 1000 950 {lab=B}
C {custom_devs/lab1_pin.sym} 980 950 0 0 {name=g13 lab=B pinnumber=1}
N 690 680 710 680 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 710 680 0 1 {name=g14 lab=VDD,VSS pinnumber=1}
N 690 740 710 740 {lab=B}
C {custom_devs/lab1_pin.sym} 710 740 0 1 {name=g15 lab=B pinnumber=1}
N 690 710 710 710 {lab=A}
C {custom_devs/lab1_pin.sym} 710 710 0 1 {name=g16 lab=A pinnumber=1}
N 670 770 690 770 {lab=OUT}
C {custom_devs/lab1_pin.sym} 670 770 0 0 {name=g17 lab=OUT pinnumber=1}
C {devices/title.sym} 760 600 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/NMOS.sym} 1000 920 0 0 {name=MN2 spiceprefix=N LN1='F1*1.0' WN1='F1*10' AD='F1*J1*10' AS='F1*J1*10' PD='J1*2+F1*10' PS='J1*2+F1*10' NF=1}
C {spice/sym/PMOS.sym} 1000 780 0 0 {name=MP2 spiceprefix=N NF=1 WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LP1='F1*1.0'}
C {spice/sym/PMOS.sym} 1000 700 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' NF=1}
C {spice/sym/NMOS.sym} 870 920 0 0 {name=MN1 spiceprefix=N NF=1 WN1='F1*10' AD='F1*J1*10' AS='F1*J1*10' PD='J1*2+F1*10' PS='J1*2+F1*10' LN1='F1*1.0'}
C {devices/ipin.sym} 690 680 0 0 {name=g18 lab=VDD,VSS pinnumber=0}
C {devices/ipin.sym} 690 710 0 0 {name=g19 lab=A pinnumber=0}
C {devices/ipin.sym} 690 740 0 0 {name=g20 lab=B pinnumber=0}
C {devices/opin.sym} 690 770 0 0 {name=g21 lab=OUT pinnumber=1}
