v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 210 230 240 230 {lab=INN}
N 210 190 250 190 {lab=VDD,VSS}
N 210 210 240 210 {lab=EN}
N 600 370 620 370 {lab=IN}
N 610 390 620 390 {lab=VDD,VSS}
N 390 350 430 350 {lab=EN}
N 420 370 430 370 {lab=VDD,VSS}
N 390 440 430 440 {lab=INN}
N 420 460 430 460 {lab=VDD,VSS}
N 490 440 550 440 {lab=IN}
N 550 370 550 440 {lab=IN}
N 550 370 600 370 {lab=IN}
N 490 350 620 350 {lab=E}
N 710 500 710 520 {lab=VSS}
N 790 500 790 520 {lab=VSS}
N 680 360 830 360 {lab=OP}
N 680 380 830 380 {lab=ON}
N 710 380 710 400 {lab=ON}
N 790 360 790 400 {lab=OP}
C {custom_devs/title.sym} 190 70 0 0 {name=l1 author="Kenneth Martin"}
C {custom_devs/lab1_pin.sym} 240 230 0 1 {name=g1 lab=INN pinnumber=1}
C {custom_devs/lab_pin2.sym} 250 190 0 1 {name=g2 lab=VDD,VSS pinnumber=1}
C {custom_devs/ipin.sym} 210 230 0 0 {name=g120 lab=INN pinnumber=0}
C {custom_devs/ipin.sym} 210 190 0 0 {name=g121 lab=VDD,VSS pinnumber=0}
C {custom_devs/lab1_pin.sym} 240 210 0 1 {name=g6 lab=EN pinnumber=1}
C {custom_devs/ipin.sym} 210 210 0 0 {name=g8 lab=EN pinnumber=0}
C {diglib28/sym/SE2DIFFb_1X2.sym} 620 340 0 0 {name=SE2DIFF}
C {custom_devs/lab_pin2.sym} 610 390 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab_wire2.sym} 830 360 0 0 {name=l2 sig_type=std_logic lab=OP}
C {custom_devs/lab_wire2.sym} 830 380 0 0 {name=l3 sig_type=std_logic lab=ON}
C {custom_devs/lab1_pin.sym} 390 350 0 0 {name=g10 lab=EN pinnumber=1}
C {custom_devs/lab_pin2.sym} 420 370 0 0 {name=g11 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 430 320 0 0 {name=INV_IDL5  IR=36u IF=33u k=2}
C {custom_devs/lab1_wire.sym} 570 350 0 0 {name=g12 lab=E pinnumber=1}
C {custom_devs/lab1_pin.sym} 390 440 0 0 {name=g14 lab=INN pinnumber=1}
C {custom_devs/lab_pin2.sym} 420 460 0 0 {name=g18 lab=VDD,VSS pinnumber=1}
C {diglib28/sym/IDL_INV1.sym} 430 410 0 0 {name=INV_IDL6  IR=36u IF=33u k=2}
C {custom_devs/lab1_wire.sym} 570 370 0 0 {name=g19 lab=IN pinnumber=1}
C {spice/sym/CAP.sym} 730 400 1 0 {name=CLD2 spiceprefix=C VALUE=1.8F m=1}
C {custom_devs/lab_pin2.sym} 710 520 0 1 {name=g3 lab=VSS pinnumber=1}
C {spice/sym/CAP.sym} 810 400 1 0 {name=CLD1 spiceprefix=C VALUE=1.8F m=1}
C {custom_devs/lab_pin2.sym} 790 520 0 1 {name=g4 lab=VSS pinnumber=1}
