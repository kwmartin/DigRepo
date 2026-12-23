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
N 1200 730 1210 730 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1210 730 0 1 {name=g1 lab=VDD pinnumber=1}
N 1200 890 1210 890 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1210 890 0 1 {name=g2 lab=VSS pinnumber=1}
N 1190 710 1190 690 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1190 690 0 1 {name=g3 lab=VDD pinnumber=1}
N 1190 930 1190 910 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1190 930 0 1 {name=g4 lab=VSS pinnumber=1}
N 1020 930 1020 910 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1020 930 0 1 {name=g5 lab=VSS pinnumber=1}
N 1020 710 1020 690 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1020 690 0 1 {name=g6 lab=VDD pinnumber=1}
N 920 880 980 880 {lab=IN}
N 920 880 920 810 {lab=IN}
N 900 810 920 810 {lab=IN}
N 920 810 920 740 {lab=IN}
N 920 740 980 740 {lab=IN}
C {custom_devs/lab1_pin.sym} 900 810 0 0 {name=g7 lab=IN pinnumber=1}
N 1030 890 1040 890 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1040 890 0 1 {name=g8 lab=VSS pinnumber=1}
N 1030 730 1040 730 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1040 730 0 1 {name=g9 lab=VDD pinnumber=1}
N 730 690 750 690 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 750 690 0 1 {name=g10 lab=VDD,VSS pinnumber=1}
N 730 720 750 720 {lab=IN}
C {custom_devs/lab1_pin.sym} 750 720 0 1 {name=g11 lab=IN pinnumber=1}
N 710 750 730 750 {lab=OUT}
C {custom_devs/lab1_pin.sym} 710 750 0 0 {name=g12 lab=OUT pinnumber=1}
N 1020 850 1020 810 {lab=ND1}
N 1020 810 1020 770 {lab=ND1}
N 1020 810 1090 810 {lab=ND1}
N 1090 880 1150 880 {lab=ND1}
N 1090 880 1090 810 {lab=ND1}
N 1090 740 1150 740 {lab=ND1}
N 1090 810 1090 740 {lab=ND1}
C {custom_devs/lab1_pin.sym} 1020 830 0 1 {name=g13 lab=ND1 pinnumber=1}
N 1190 810 1190 770 {lab=OUT}
N 1190 810 1210 810 {lab=OUT}
N 1190 850 1190 810 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1210 810 0 1 {name=g14 lab=OUT pinnumber=1}
C {devices/title.sym} 800 610 0 0 {name=l1 author="Kenneth Martin"}
C {spice/sym/PMOS.sym} 1150 710 0 0 {name=MP2 spiceprefix=N NF=2 WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' LP1='F1*1.0'}
C {spice/sym/NMOS.sym} 1150 850 0 0 {name=MN2 spiceprefix=N NF=2 WN1='F1*10' AD='F1*J1*10' AS='F1*J1*10' PD='J1*2+F1*10' PS='J1*2+F1*10' LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 980 850 0 0 {name=MN1 spiceprefix=N WN1='F1*10' AD='F1*J1*10' AS='F1*J1*10' PD='J1*2+F1*10' PS='J1*2+F1*10' NF=1 LN1='F1*1.0'}
C {devices/ipin.sym} 730 720 0 0 {name=g15 lab=IN pinnumber=0}
C {devices/ipin.sym} 730 690 0 0 {name=g16 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 730 750 0 0 {name=g17 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 980 710 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*20' AD='F1*J1*20' AS='F1*J1*20' PD='J1*2+F1*20' PS='J1*2+F1*20' NF=1}
