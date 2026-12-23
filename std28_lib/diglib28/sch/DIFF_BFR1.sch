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
N 400 630 420 630 {lab=OP}
N 400 660 420 660 {lab=ON}
N 420 570 440 570 {lab=DP}
N 420 600 440 600 {lab=DN}
N 850 750 860 750 {lab=VDD}
N 870 710 870 730 {lab=VDD}
N 1100 750 1110 750 {lab=VDD}
N 1090 710 1090 730 {lab=VDD}
N 910 900 940 900 {lab=QP}
N 940 820 940 900 {lab=QP}
N 1090 840 1090 870 {lab=QP}
N 1240 840 1260 840 {lab=QP}
N 1090 820 1090 840 {lab=QP}
N 1090 790 1090 820 {lab=QP}
N 940 820 1090 820 {lab=QP}
N 940 760 940 820 {lab=QP}
N 910 760 940 760 {lab=QP}
N 1090 840 1240 840 {lab=QP}
N 1240 790 1240 840 {lab=QP}
N 1240 840 1240 870 {lab=QP}
N 1020 900 1050 900 {lab=ON}
N 1020 840 1020 900 {lab=ON}
N 870 840 870 870 {lab=ON}
N 690 840 710 840 {lab=ON}
N 710 840 870 840 {lab=ON}
N 870 790 870 840 {lab=ON}
N 870 840 1020 840 {lab=ON}
N 1020 760 1020 840 {lab=ON}
N 1020 760 1050 760 {lab=ON}
N 710 790 710 840 {lab=ON}
N 710 840 710 870 {lab=ON}
N 710 930 710 950 {lab=VSS}
N 710 710 710 730 {lab=VDD}
N 590 900 610 900 {lab=DP}
N 610 900 670 900 {lab=DP}
N 610 760 610 900 {lab=DP}
N 610 760 670 760 {lab=DP}
N 720 910 730 910 {lab=VSS}
N 720 750 730 750 {lab=VDD}
N 1220 750 1230 750 {lab=VDD}
N 1220 910 1230 910 {lab=VSS}
N 1340 900 1360 900 {lab=DN}
N 1340 760 1340 900 {lab=DN}
N 1280 900 1340 900 {lab=DN}
N 1280 760 1340 760 {lab=DN}
N 1240 710 1240 730 {lab=VDD}
N 1240 930 1240 950 {lab=VSS}
N 870 930 870 950 {lab=VSS}
N 850 910 860 910 {lab=VSS}
N 1100 910 1110 910 {lab=VSS}
N 1090 930 1090 950 {lab=VSS}
N 990 600 990 620 {lab=VSS}
N 1030 540 1030 560 {lab=VDD}
N 1020 560 1030 560 {lab=VDD}
N 950 540 950 560 {lab=VDD}
N 950 560 960 560 {lab=VDD}
N 980 540 980 550 {lab=VDD}
N 420 540 440 540 {lab=VDD,VSS}
N 1240 950 1240 970 {lab=VSS}
N 870 950 870 970 {lab=VSS}
C {custom_devs/lab1_pin.sym} 400 630 0 0 {name=g1 lab=OP pinnumber=1}
C {custom_devs/lab1_pin.sym} 400 660 0 0 {name=g2 lab=ON pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 570 0 1 {name=g3 lab=DP pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 600 0 1 {name=g4 lab=DN pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 750 0 0 {name=g5 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 710 0 1 {name=g6 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 750 0 1 {name=g7 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 710 0 1 {name=g8 lab=VDD pinnumber=1}
C {custom_devs/lab_wire2.sym} 1260 840 0 0 {name=g9 lab=OP pinnumber=1}
C {custom_devs/lab_wire2.sym} 705 840 0 0 {name=g10 lab=ON pinnumber=1}
C {custom_devs/lab_pin2.sym} 710 950 0 1 {name=g11 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 710 710 0 1 {name=g12 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 590 900 0 0 {name=g13 lab=DP pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 910 0 1 {name=g14 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 730 750 0 1 {name=g15 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1220 750 0 0 {name=g16 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1220 910 0 0 {name=g17 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1360 900 0 1 {name=g18 lab=DN pinnumber=1}
C {custom_devs/lab_pin2.sym} 1240 710 0 1 {name=g19 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1240 970 0 1 {name=g20 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 870 970 0 1 {name=g21 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 850 910 0 0 {name=g22 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1110 910 0 1 {name=g23 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1090 950 0 1 {name=g24 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 620 0 1 {name=g25 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 1030 540 0 1 {name=g26 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 950 540 0 0 {name=g27 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 980 540 0 1 {name=g28 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 440 540 0 1 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/opin.sym} 420 630 0 0 {name=g30 lab=OP pinnumber=1}
C {custom_devs/opin.sym} 420 660 0 0 {name=g31 lab=ON pinnumber=1}
C {custom_devs/ipin.sym} 420 570 0 0 {name=g32 lab=DP pinnumber=0}
C {custom_devs/ipin.sym} 420 600 0 0 {name=g33 lab=DN pinnumber=0}
C {spice/sym/PMOS.sym} 910 730 0 1 {name=MP2 spiceprefix=N LP1='F1*1.0' WP1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=1}
C {spice/sym/PMOS.sym} 1050 730 0 0 {name=MP3 spiceprefix=N LP1='F1*1.0' WP1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=1}
C {spice/sym/PMOS.sym} 670 730 0 0 {name=MP1 spiceprefix=N LP1='F1*1.0' WP1='F1*22.5' AD='F1*J1*22.5' AS='F1*J1*22.5' PD='J1*2+F1*22.5' PS='J1*2+F1*22.5' NF=1}
C {spice/sym/NMOS.sym} 670 870 0 0 {name=MN1 spiceprefix=N WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' NF=1 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1280 870 0 1 {name=MN4 spiceprefix=N WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' NF=1 LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 910 870 0 1 {name=MN2 spiceprefix=N NF=1 WN1='F1*4' AD='F1*J1*4' AS='F1*J1*4' PD='J1*2+F1*4' PS='J1*2+F1*4' LN1='F1*1.0'}
C {spice/sym/NMOS.sym} 1050 870 0 0 {name=MN3 spiceprefix=N NF=1 WN1='F1*4' AD='F1*J1*4' AS='F1*J1*4' PD='J1*2+F1*4' PS='J1*2+F1*4' LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 1280 730 0 1 {name=MP4 spiceprefix=N NF=1 WP1='F1*22.5' AD='F1*J1*22.5' AS='F1*J1*22.5' PD='J1*2+F1*22.5' PS='J1*2+F1*22.5' LP1='F1*1.0'}
C {spice/sym/PMOS.sym} 960 600 3 0 {name=MPBYPS spiceprefix=N LP1='F1*21' NF=1 WP1='F1*17/3' AD='F1*J1*17/3' AS='F1*J1*17/3' PD='J1*2+F1*17/3' PS='J1*2+F1*17/3'}
C {custom_devs/title.sym} 490 450 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 420 540 0 0 {name=g34 lab=VDD,VSS pinnumber=0}
