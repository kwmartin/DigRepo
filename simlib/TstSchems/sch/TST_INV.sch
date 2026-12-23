v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
C {../sym/TST_INV.sym} 240 50 0 0 {name=1}
C {custom_devs/lab1_pin.sym} 230 80 0 0 {name=p1 lab=IN pinnumber=1}
N 230 80 250 80 {lab=IN}
N 330 80 350 80 {lab=OUT}
C {custom_devs/lab1_pin.sym} 350 80 0 1 {name=p2 lab=OUT pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 110 0 0 {name=p3 lab=VDD,VSS pinnumber=1}
N 230 110 250 110 {lab=VDD,VSS}
C {devices/ipin.sym} 80 40 0 0 {name=p4 lab=VDD,VSS pinnumber=0}
N 80 40 100 40 {lab=VDD,VSS}
C {custom_devs/lab_pin2.sym} 100 40 0 1 {name=p5 lab=VDD,VSS pinnumber=1}
C {devices/ipin.sym} 80 60 0 0 {name=p6 lab=IN pinnumber=0}
N 80 60 100 60 {lab=IN}
C {custom_devs/lab1_pin.sym} 100 60 0 1 {name=p7 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 70 100 0 0 {name=p8 lab=OUT pinnumber=1}
N 70 100 90 100 {lab=OUT}
C {devices/opin.sym} 90 100 0 0 {name=p9 lab=OUT pinnumber=0}
