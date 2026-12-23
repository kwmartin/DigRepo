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
N 720 700 740 700 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 740 700 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
N 720 730 740 730 {lab=IN}
C {custom_devs/lab1_pin.sym} 740 730 0 1 {name=g2 lab=IN pinnumber=1}
N 700 760 720 760 {lab=OUT}
C {custom_devs/lab1_pin.sym} 700 760 0 0 {name=g3 lab=OUT pinnumber=1}
N 1010 940 1010 920 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1010 940 0 1 {name=g4 lab=VSS pinnumber=1}
N 1010 720 1010 700 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1010 700 0 1 {name=g5 lab=VDD pinnumber=1}
N 890 820 910 820 {lab=IN}
N 910 750 970 750 {lab=IN}
N 910 820 910 750 {lab=IN}
N 910 890 910 820 {lab=IN}
N 910 890 970 890 {lab=IN}
C {custom_devs/lab1_pin.sym} 890 820 0 0 {name=g6 lab=IN pinnumber=1}
N 1020 900 1030 900 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1030 900 0 1 {name=g7 lab=VSS pinnumber=1}
N 1020 740 1030 740 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1030 740 0 1 {name=g8 lab=VDD pinnumber=1}
N 1080 890 1140 890 {lab=N1429}
N 1080 890 1080 820 {lab=N1429}
N 1080 750 1140 750 {lab=N1429}
N 1080 820 1080 750 {lab=N1429}
N 1010 820 1080 820 {lab=N1429}
N 1010 860 1010 820 {lab=N1429}
N 1010 820 1010 780 {lab=N1429}
C {custom_devs/lab1_pin.sym} 1080 855 0 1 {name=g9 lab=N1429 pinnumber=1}
N 1180 820 1200 820 {lab=OUT}
N 1180 860 1180 820 {lab=OUT}
N 1180 820 1180 780 {lab=OUT}
C {custom_devs/lab1_pin.sym} 1200 820 0 1 {name=g10 lab=OUT pinnumber=1}
N 1190 740 1200 740 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1200 740 0 1 {name=g11 lab=VDD pinnumber=1}
N 1190 900 1200 900 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1200 900 0 1 {name=g12 lab=VSS pinnumber=1}
N 1180 720 1180 700 {lab=VDD}
C {custom_devs/lab_pin2.sym} 1180 700 0 1 {name=g13 lab=VDD pinnumber=1}
N 1180 940 1180 920 {lab=VSS}
C {custom_devs/lab_pin2.sym} 1180 940 0 1 {name=g14 lab=VSS pinnumber=1}
C {devices/title.sym} 790 620 0 0 {name=l1 author="Kenneth Martin"}
C {devices/ipin.sym} 720 730 0 0 {name=g15 lab=IN pinnumber=0}
C {devices/ipin.sym} 720 700 0 0 {name=g16 lab=VDD,VSS pinnumber=0}
C {devices/opin.sym} 720 760 0 0 {name=g17 lab=OUT pinnumber=1}
C {spice/sym/NMOS.sym} 970 860 0 0 {name=MN_1 spiceprefix=N WN1='F1*4' AD='F1*J1*4' AS='F1*J1*4' PD='J1*2+F1*4' PS='J1*2+F1*4' NF=1 LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 970 720 0 0 {name=MP_2 spiceprefix=N LP1='F1*1.0' WP1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' NF=1}
C {spice/sym/NMOS.sym} 1140 860 0 0 {name=MN_3 spiceprefix=N NF=1 WN1='F1*4' AD='F1*J1*4' AS='F1*J1*4' PD='J1*2+F1*4' PS='J1*2+F1*4' LN1='F1*1.0'}
C {spice/sym/PMOS.sym} 1140 720 0 0 {name=MP_4 spiceprefix=N NF=1 WP1='F1*8' AD='F1*J1*8' AS='F1*J1*8' PD='J1*2+F1*8' PS='J1*2+F1*8' LP1='F1*1.0'}
