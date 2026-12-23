v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 200 110 230 110 {lab=IN}
N 200 80 230 80 {lab=VDD,VSS}
N 340 80 370 80 {lab=OUT}
N 550 340 550 360 {lab=VSS}
N 550 200 550 240 {lab=NINT}
N 650 200 650 240 {lab=NINT}
N 550 200 690 200 {lab=NINT}
N 290 340 290 360 {lab=VSS}
N 290 200 290 240 {lab=IN}
N 260 200 290 200 {lab=IN}
N 650 440 650 460 {lab=VSS}
N 650 300 650 340 {lab=PRB}
N 460 320 460 340 {lab=VSS}
N 460 200 460 240 {lab=NINT}
N 460 200 550 200 {lab=NINT}
N 770 200 790 200 {lab=OUT}
N 480 700 480 720 {lab=VSS}
N 480 480 480 500 {lab=VDD}
N 480 580 480 620 {lab=NINT}
N 480 600 500 600 {lab=NINT}
C {custom_devs/lab1_pin.sym} 230 110 0 1 {name=g1 lab=IN pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 80 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 340 80 0 0 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 200 110 0 0 {name=g9 lab=IN pinnumber=0}
C {custom_devs/opin.sym} 370 80 0 0 {name=g10 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 200 80 0 0 {name=g11 lab=VDD,VSS pinnumber=0}
C {custom_devs/bsource.sym} 650 270 0 0 {name=B1 VAR=I FUNC="0.25*IF*k*
+ (1.0+tanh((V(IN)-0.5*V(VDD))/0.01))*
+ (1.0-tanh((0.04-V(OUT))*100.0))
+ -0.25*IR*k*
+ (1.0-tanh((V(IN)-0.5*V(VDD))/0.01))*
+ (1.0-tanh((V(OUT)+0.04-V(VDD))*100.0))"}
C {spice/sym/CAP.sym} 570 240 1 0 {name=C1 spiceprefix=C VALUE='k*0.46F' m=1}
C {custom_devs/lab_pin2.sym} 550 360 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 790 200 0 1 {name=g4 lab=OUT pinnumber=1}
C {spice/sym/CAP.sym} 310 240 1 0 {name=CIN spiceprefix=C VALUE='k*0.46F' m=1}
C {custom_devs/lab_pin2.sym} 290 360 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 200 0 0 {name=g5 lab=IN pinnumber=1}
C {spice/sym/VDC.sym} 610 340 0 0 {name=PRB1 spiceprefix=V VALUE=0.0}
C {custom_devs/lab_pin2.sym} 650 460 0 1 {name=g7 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 650 320 0 1 {name=g4 lab=PRB pinnumber=1}
C {spice/sym/RES.sym} 480 240 1 0 {name=R1 VALUE=100MEG m=1}
C {custom_devs/lab_pin2.sym} 460 340 0 1 {name=g6 lab=VSS pinnumber=1}
C {custom_devs/lab1_wire.sym} 620 200 0 0 {name=p1 sig_type=std_logic lab=NINT}
C {spice/sym/LIM.sym} 620 140 0 0 {name=LIM FUNC="V(NINT) > V(VDD) ? V(VDD) : V(NINT) < V(VSS) ? V(VSS) : V(NINT)"}
C {spice/sym/idiode.sym} 400 620 2 1 {name=diode1 gd=200.0}
C {spice/sym/idiode.sym} 400 740 2 1 {name=diode2 gd=200.0}
C {custom_devs/lab_pin2.sym} 480 720 0 1 {name=g8 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 480 480 0 1 {name=g12 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 500 600 0 1 {name=g13 lab=NINT pinnumber=1}
