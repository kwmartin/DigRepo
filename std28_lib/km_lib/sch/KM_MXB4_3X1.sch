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
N 210 230 240 230 {lab=SN}
N 210 260 240 260 {lab=A}
N 210 290 240 290 {lab=B}
N 200 320 230 320 {lab=OUT}
N 580 610 610 610 {lab=SN}
N 670 610 700 610 {lab=S}
N 210 190 240 190 {lab=VDD,VSS}
N 600 630 610 630 {lab=VDD,VSS}
N 520 490 540 490 {lab=S,SN}
N 530 510 540 510 {lab=VDD,VSS}
N 520 350 540 350 {lab=SN,S}
N 520 390 540 390 {lab=A,B}
N 520 450 540 450 {lab=A,B}
N 680 470 700 470 {lab=NN[0:1]}
N 620 520 620 540 {lab=VSS}
N 680 370 700 370 {lab=NP[0:1]}
N 620 300 620 320 {lab=VDD}
N 820 420 840 420 {lab=OUT}
N 750 440 760 440 {lab=VDD,VSS}
N 680 420 760 420 {lab=#net1}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {\{name=g1 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 260 0 1 {\{name=g2 lab=A pinnumber=1}
C {custom_devs/lab1_pin.sym} 240 290 0 1 {\{name=g3 lab=B pinnumber=1}
C {custom_devs/lab1_pin.sym} 200 320 0 0 {\{name=g4 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 580 610 0 0 {\{name=g5 lab=SN pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 610 0 1 {\{name=g6 lab=S pinnumber=1}
C {custom_devs/lab_pin2.sym} 240 190 0 1 {\{name=g8 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 600 630 0 0 {\{name=g18 lab=VDD,VSS pinnumber=1}
C {custom_devs/title.sym} 190 70 0 0 {\{name=l1 author="Kenneth Martin"}
C {custom_devs/ipin.sym} 210 230 0 0 {\{name=g36 lab=SN pinnumber=0}
C {custom_devs/ipin.sym} 210 260 0 0 {\{name=g37 lab=A pinnumber=0}
C {custom_devs/ipin.sym} 210 290 0 0 {\{name=g38 lab=B pinnumber=0}
C {diglib28/sym/INV2_1X1.sym} 610 580 0 0 {name=INV_1}
C {custom_devs/opin.sym} 230 320 0 0 {\{name=g39 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 210 190 0 0 {\{name=g40 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 520 490 0 0 {\{name=g5 lab=S,SN pinnumber=1}
C {custom_devs/lab_pin2.sym} 530 510 0 0 {\{name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 350 0 0 {\{name=g7 lab=SN,S pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 390 0 0 {\{name=g8 lab=A,B pinnumber=1}
C {custom_devs/lab1_pin.sym} 520 450 0 0 {\{name=g9 lab=A,B pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 300 0 1 {\{name=g10 lab=VDD pinnumber=1}
C {custom_devs/lab1_pin.sym} 700 470 0 1 {\{name=g11 lab=NN[0:1] pinnumber=1}
C {km_lib/sym/KM_TRN_ARRY2B_12.sym} 540 320 0 0 {name=TARY[0:1] spiceprefix=X NF=1 $ARRAY=2}
C {custom_devs/lab1_pin.sym} 700 370 0 1 {\{name=g11 lab=NP[0:1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 620 540 0 1 {\{name=g10 lab=VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 840 420 0 1 {\{name=g7 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 750 440 0 0 {\{name=g19 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 760 390 0 0 {name=INV_2}
