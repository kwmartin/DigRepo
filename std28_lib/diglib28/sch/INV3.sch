v {xschem version=3.4.8RC file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
F {}
E {}
N 210 100 240 100 {lab=VDD,VSS}
N 210 130 240 130 {lab=IN}
N 1090 440 1100 440 {lab=VDD}
N 1090 580 1100 580 {lab=VSS}
N 1080 600 1080 620 {lab=VSS}
N 1080 400 1080 420 {lab=VDD}
N 1080 480 1080 510 {lab=OUT}
N 1080 510 1130 510 {lab=OUT}
N 1080 510 1080 540 {lab=OUT}
N 980 510 1010 510 {lab=IN}
N 1010 450 1010 510 {lab=IN}
N 1010 450 1040 450 {lab=IN}
N 1010 510 1010 570 {lab=IN}
N 1010 570 1040 570 {lab=IN}
N 200 160 230 160 {lab=OUT}
C {custom_devs/lab_pin2.sym} 240 100 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 130 0 1 {name=g2 lab=IN pinnumber=1}
C {devices/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}}
C {devices/ipin.sym} 210 130 0 0 {name=g9 lab=IN pinnumber=0}
C {devices/ipin.sym} 210 100 0 0 {name=g10 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 1100 440 0 1 {name=g3 lab=VDD pinnumber=1}
C {custom_devs/lab_pin2.sym} 1100 580 0 1 {name=g4 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 620 0 1 {name=g5 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1080 400 0 1 {name=g6 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 1130 510 0 1 {name=g7 lab=OUT pinnumber=1}
C {spice/sym/PMOS.sym} 1040 420 0 0 {name=MP1 MODEL=PMOS spiceprefix=N LP1='F1*1.0' WP1='F1*15' AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15' NF=1}
C {spice/sym/NMOS.sym} 1040 540 0 0 {name=MN1 MODEL=NMOS spiceprefix=N NF=1 WN1='F1*12' AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12' LN1='F1*1.0'}
C {custom_devs/lab1_pin.sym} 980 510 0 0 {name=g5 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 160 0 0 {name=g3 lab=OUT pinnumber=1}
C {devices/opin.sym} 230 160 0 0 {name=g11 lab=OUT pinnumber=1}
