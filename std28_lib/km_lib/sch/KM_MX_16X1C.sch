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
N 190 220 210 220 {lab=VDD,VSS}
N 170 350 190 350 {lab=OUT}
N 190 250 210 250 {lab=SA[3:0]}
N 190 320 210 320 {lab=D[15:0]}
N 660 400 680 400 {lab=DA[3]}
N 470 440 480 440 {lab=VDD,VSS}
N 460 420 480 420 {lab=D[15:12]}
N 460 400 480 400 {lab=SA[3:0]}
N 460 510 480 510 {lab=SA[3:0]}
N 470 550 480 550 {lab=VDD,VSS}
N 460 530 480 530 {lab=D[11:8]}
N 660 510 680 510 {lab=DA[2]}
N 660 620 680 620 {lab=DA[1]}
N 460 640 480 640 {lab=D[7:4]}
N 470 660 480 660 {lab=VDD,VSS}
N 460 620 480 620 {lab=SA[3:0]}
N 660 720 680 720 {lab=DA[0]}
N 460 740 480 740 {lab=D[3:0]}
N 470 760 480 760 {lab=VDD,VSS}
N 460 720 480 720 {lab=SA[3:0]}
N 1070 380 1090 380 {lab=OUT}
N 870 400 890 400 {lab=DA[3:0]}
N 880 420 890 420 {lab=VDD,VSS}
N 870 380 890 380 {lab=SB[3:0]}
N 190 280 210 280 {lab=SB[3:0]}
C {custom_devs/lab_pin2.sym} 210 220 0 1 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 170 350 0 0 {name=g2 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 250 0 1 {name=g3 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 210 320 0 1 {name=g4 lab=D[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 400 0 1 {name=g5 lab=DA[3] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 440 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 420 0 0 {name=g7 lab=D[15:12] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 400 0 0 {name=g8 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 510 0 0 {name=g15 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 550 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 530 0 0 {name=g17 lab=D[11:8] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 510 0 1 {name=g18 lab=DA[2] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 620 0 1 {name=g19 lab=DA[1] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 640 0 0 {name=g20 lab=D[7:4] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 660 0 0 {name=g21 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 620 0 0 {name=g22 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 680 720 0 1 {name=g23 lab=DA[0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 740 0 0 {name=g24 lab=D[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 470 760 0 0 {name=g25 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 460 720 0 0 {name=g26 lab=SA[3:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1090 380 0 1 {name=g27 lab=OUT pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 400 0 0 {name=g28 lab=DA[3:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 880 420 0 0 {name=g29 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 870 380 0 0 {name=g30 lab=SB[3:0] pinnumber=1}
C {custom_devs/title.sym} 260 140 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/opin.sym} 190 350 0 0 {name=g31 lab=OUT pinnumber=1}
C {custom_devs/ipin.sym} 190 220 0 0 {name=g32 lab=VDD,VSS pinnumber=0}
C {custom_devs/ipin.sym} 190 250 0 0 {name=g33 lab=SA[3:0] pinnumber=0}
C {custom_devs/ipin.sym} 190 320 0 0 {name=g34 lab=D[15:0] pinnumber=0}
C {km_lib/sym/KM_MX_4X1.sym} 480 370 0 0 {name=MX3 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 480 480 0 0 {name=MX2 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 480 590 0 0 {name=MX1 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 480 690 0 0 {name=MX0 spiceprefix=X}
C {km_lib/sym/KM_MX_4X1.sym} 890 350 0 0 {name=MX_OUT spiceprefix=X}
C {custom_devs/lab1_pin.sym} 210 280 0 1 {name=g35 lab=SB[3:0] pinnumber=1}
C {custom_devs/ipin.sym} 190 280 0 0 {name=g36 lab=SB[3:0] pinnumber=0}
