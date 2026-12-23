v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 120 90 140 90 {lab=VDD,VSS}
N 260 200 270 200 {lab=VDD,VSS}
N 440 200 450 200 {lab=VDD,VSS}
N 540 320 540 340 {lab=VSS}
N 260 180 270 180 {lab=INV0}
N 510 180 520 180 {lab=NV2}
N 520 180 560 180 {lab=NV2}
N 540 180 540 220 {lab=NV2}
N 440 440 450 440 {lab=VDD,VSS}
N 540 560 540 580 {lab=VSS}
N 510 420 520 420 {lab=NV4}
N 520 420 560 420 {lab=NV4}
N 540 420 540 460 {lab=NV4}
N 110 120 130 120 {lab=INV0}
N 380 320 380 340 {lab=VSS}
N 380 180 380 220 {lab=NV1}
N 330 180 450 180 {lab=NV1}
N 380 560 380 580 {lab=VSS}
N 380 420 380 460 {lab=NV3}
N 260 440 270 440 {lab=VDD,VSS}
N 250 420 270 420 {lab=INV0}
N 330 420 450 420 {lab=NV3}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab_pin2.sym} 140 90 0 1 {name=g3 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 120 90 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab_pin2.sym} 260 200 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 260 180 0 0 {name=g14 lab=INV0
 pinnumber=1}
C {diglib28/sym/INV2_1X1.sym} 270 150 0 0 {name=INV_1}
C {custom_devs/lab_pin2.sym} 440 200 0 0 {name=g16 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 450 150 0 0 {name=INV_2}
C {custom_devs/lab_wire2.sym} 400 180 0 0 {name=l2 sig_type=std_logic lab=NV1}
C {custom_devs/lab_wire2.sym} 520 180 0 0 {name=l3 sig_type=std_logic lab=NV2}
C {spice/sym/CAP.sym} 560 220 1 0 {name=C2 spiceprefix=C VALUE=8F m=1}
C {custom_devs/lab_pin2.sym} 540 340 0 1 {name=g18 lab=VSS pinnumber=1}
C {custom_devs/lab_pin2.sym} 440 440 0 0 {name=g15 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/INV4_1X1.sym} 450 390 0 0 {name=INV_3}
C {custom_devs/lab_wire2.sym} 520 420 0 0 {name=l4 sig_type=std_logic lab=NV4}
C {spice/sym/CAP.sym} 560 460 1 0 {name=C4 spiceprefix=C VALUE=8F m=1}
C {custom_devs/lab_pin2.sym} 540 580 0 1 {name=g17 lab=VSS pinnumber=1}
C {custom_devs/opin.sym} 130 120 0 0 {name=p1 lab=INV0 $ARRAY=11}
C {custom_devs/lab1_pin.sym} 110 120 0 0 {name=g1 lab=INV0 pinnumber=1}
C {custom_devs/lab_wire2.sym} 400 420 0 0 {name=l5 sig_type=std_logic lab=NV3}
C {spice/sym/CAP.sym} 400 220 1 0 {name=C1 spiceprefix=C VALUE=4F m=1}
C {custom_devs/lab_pin2.sym} 380 340 0 1 {name=g4 lab=VSS pinnumber=1}
C {spice/sym/CAP.sym} 400 460 1 0 {name=C3 spiceprefix=C VALUE=4F m=1}
C {custom_devs/lab_pin2.sym} 380 580 0 1 {name=g5 lab=VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 270 390 0 0 {name=INV_IDL1 IR=75u IF=75u k=2}
C {custom_devs/lab_pin2.sym} 260 440 0 0 {name=g6 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 250 420 0 0 {name=g7 lab=INV0 pinnumber=1}
C {diglib28/sym/SE2DIFFb_1X2.sym} 320 690 0 0 {name=X1 spiceprefix=X circuit=async}
C {diglib28/sym/SE2DIFF_1X2.sym} 320 800 0 0 {name=X2 spiceprefix=X circuit=async}
