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
N 340 200 360 200 {lab=CLN[0:7]}
N 340 180 360 180 {lab=CLP[0:7]}
N 160 180 180 180 {lab=VDD,VSS}
N 160 220 180 220 {lab=CLK}
N 160 200 180 200 {lab=INIT}
N 290 340 300 340 {lab=VDD,VSS}
N 280 320 300 320 {lab=CLK}
N 280 300 300 300 {lab=INIT}
N 280 280 300 280 {lab=VDD}
N 400 280 420 280 {lab=CLP[0:7],CLP[0:7]}
C {custom_devs/title.sym} 280 80 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 340 200 0 0 {name=g32 lab=CLN[0:7] pinnumber=1}
C {custom_devs/lab1_pin.sym} 340 180 0 0 {name=g33 lab=CLP[0:7] pinnumber=1}
C {custom_devs/lab_pin2.sym} 180 180 0 1 {name=g46 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 220 0 1 {name=g48 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 180 200 0 1 {name=g49 lab=INIT pinnumber=1}
C {custom_devs/opin.sym} 360 200 0 0 {name=g50 lab=CLN[0:7] pinnumber=1}
C {custom_devs/opin.sym} 360 180 0 0 {name=g51 lab=CLP[0:7] pinnumber=1}
C {custom_devs/ipin.sym} 160 180 0 0 {name=g52 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 160 220 0 0 {name=g54 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 160 200 0 0 {name=g55 lab=INIT pinnumber=0}
C {km_lib/sym/KM_DVD16.sym} 300 250 0 0 {name=DVD spiceprefix=X circuit=sync}
C {custom_devs/lab_pin2.sym} 290 340 0 0 {name=g40 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 320 0 0 {name=g41 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 300 0 0 {name=g42 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 280 280 0 0 {name=g43 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 420 280 0 1 {name=g44 lab=CLP[0:7],CLN[0:7] pinnumber=1}
