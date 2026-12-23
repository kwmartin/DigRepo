v {xschem version=3.1.0 file_version=1.2}
S {}
V {}
E {}
C {../sym/TST_MUX4.sym} 240 50 0 0 {name=1}
C {custom_devs/lab1_pin.sym} 230 80 0 0 {name=p1 lab=A[3:0] pinnumber=1}
N 230 80 250 80 {lab=A[3:0]}
C {custom_devs/lab1_pin.sym} 230 100 0 0 {name=p2 lab=SEL[1:0] pinnumber=1}
N 230 100 250 100 {lab=SEL[1:0]}
N 380 80 400 80 {lab=Y[3:0]}
C {custom_devs/lab1_pin.sym} 400 80 0 1 {name=p3 lab=Y[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 230 130 0 0 {name=p4 lab=VDDA,VSSA pinnumber=1}
N 230 130 250 130 {lab=VDDA,VSSA}
C {devices/ipin.sym} 80 40 0 0 {name=p5 lab=VDDA,VSSA pinnumber=0}
N 80 40 100 40 {lab=VDDA,VSSA}
C {custom_devs/lab_pin2.sym} 100 40 0 1 {name=p6 lab=VDDA,VSSA pinnumber=1}
C {devices/ipin.sym} 80 60 0 0 {name=p7 lab=A[3:0] pinnumber=0}
N 80 60 100 60 {lab=A[3:0]}
C {custom_devs/lab1_pin.sym} 100 60 0 1 {name=p8 lab=A[3:0] pinnumber=1}
C {devices/ipin.sym} 80 80 0 0 {name=p9 lab=SEL[1:0] pinnumber=0}
N 80 80 100 80 {lab=SEL[1:0]}
C {custom_devs/lab1_pin.sym} 100 80 0 1 {name=p10 lab=SEL[1:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 70 120 0 0 {name=p11 lab=Y[3:0] pinnumber=1}
N 70 120 90 120 {lab=Y[3:0]}
C {devices/opin.sym} 90 120 0 0 {name=p12 lab=Y[3:0] pinnumber=0}
