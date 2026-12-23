v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 1470 930 1480 930 {lab=VDD,VSS}
N 1460 890 1480 890 {lab=INIT}
N 1460 910 1480 910 {lab=CLK}
N 1760 870 1780 870 {lab=DATR[15:0]}
N 1760 910 1780 910 {lab=DATRN[15:0]}
N 130 160 150 160 {lab=ADDR[7:0]}
N 130 250 150 250 {lab=INIT}
N 130 220 150 220 {lab=CLK}
N 130 130 150 130 {lab=VDD,VSS}
N 2030 150 2050 150 {lab=DATR[15:0]}
N 980 830 1000 830 {lab=ADDR[7:0]}
N 1280 870 1480 870 {lab=DATAR_[15:0]}
N 990 910 1000 910 {lab=VDD,VSS}
N 980 870 1000 870 {lab=INIT}
N 980 890 1000 890 {lab=CLK}
N 700 850 700 1040 {lab=O[255:0][15:0]}
N 700 1040 1000 1040 {lab=O[255:0][15:0]}
N 540 850 700 850 {lab=O[255:0][15:0]}
N 700 850 1000 850 {lab=O[255:0][15:0]}
N 130 190 150 190 {lab=ADDQ[7:0]}
N 1280 1060 1480 1060 {lab=DATAQ_[15:0]}
N 990 1100 1000 1100 {lab=VDD,VSS}
N 980 1020 1000 1020 {lab=ADDQ[7:0]}
N 1760 1060 1780 1060 {lab=DATQ[15:0]}
N 1460 1080 1480 1080 {lab=INIT}
N 1470 1120 1480 1120 {lab=VDD,VSS}
N 1460 1100 1480 1100 {lab=CLK}
N 1760 1100 1780 1100 {lab=DATQN[15:0]}
N 980 1080 1000 1080 {lab=CLK}
N 980 1060 1000 1060 {lab=INIT}
N 2030 180 2050 180 {lab=DATQ[15:0]}
C {custom_devs/lab_pin2.sym} 1470 930 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 890 0 0 {name=g2 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 910 0 0 {name=g3 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1780 870 0 1 {name=g4 lab=DATR[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1780 910 0 1 {name=g5 lab=DATRN[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 160 0 1 {name=g6 lab=ADDR[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 250 0 1 {name=g7 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 220 0 1 {name=g8 lab=CLK pinnumber=1}
C {custom_devs/lab_pin2.sym} 150 130 0 1 {name=g9 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 2030 150 0 0 {name=g10 lab=DATR[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 830 0 0 {name=g11 lab=ADDR[7:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1380 870 0 0 {name=g12 lab=DATAR_[15:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 910 0 0 {name=g13 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 870 0 0 {name=g14 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 890 0 0 {name=g15 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 150 190 0 1 {name=g18 lab=ADDQ[7:0] pinnumber=1}
C {custom_devs/lab1_wire.sym} 1380 1060 0 0 {name=g19 lab=DATAQ_[15:0] pinnumber=1}
C {custom_devs/lab_pin2.sym} 990 1100 0 0 {name=g20 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 1020 0 0 {name=g21 lab=ADDQ[7:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1780 1060 0 1 {name=g22 lab=DATQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 1080 0 0 {name=g23 lab=INIT pinnumber=1}
C {custom_devs/lab_pin2.sym} 1470 1120 0 0 {name=g24 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1460 1100 0 0 {name=g25 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 1780 1100 0 1 {name=g26 lab=DATQN[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 1080 0 0 {name=g27 lab=CLK pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 1060 0 0 {name=g28 lab=INIT pinnumber=1}
C {custom_devs/lab1_pin.sym} 2030 180 0 0 {name=g29 lab=DATQ[15:0] pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {km_lib/sym/KM_REG16.sym} 1480 840 0 0 {name=REG1}
C {custom_devs/ipin.sym} 130 160 0 0 {name=g30 lab=ADDR[7:0] pinnumber=0}
C {custom_devs/ipin.sym} 130 250 0 0 {name=g31 lab=INIT pinnumber=0}
C {custom_devs/ipin.sym} 130 220 0 0 {name=g32 lab=CLK pinnumber=0}
C {custom_devs/ipin.sym} 130 130 0 0 {name=g33 lab=VDD,VSS pinnumber=0}
C {custom_devs/opin.sym} 2050 150 0 0 {name=g34 lab=DATR[15:0] pinnumber=1}
C {km_lib/sym/M2M_ROM_DCDR.sym} 1000 800 0 0 {name=ROM_DCDR1}
C {custom_devs/ipin.sym} 130 190 0 0 {name=g35 lab=ADDQ[7:0] pinnumber=0}
C {km_lib/sym/M2M_ROM_DCDR.sym} 1000 990 0 0 {name=ROM_DCDR2}
C {km_lib/sym/KM_REG16.sym} 1480 1030 0 0 {name=REG2}
C {custom_devs/opin.sym} 2050 180 0 0 {name=g36 lab=DATQ[15:0] pinnumber=1}
C {custom_devs/lab1_pin.sym} 540 850 0 0 {name=g37 lab=O[255:0][15:0] pinnumber=1}
N 1760 870 1620 870 {lab=DATR[15:0]}
N 1760 910 1620 910 {lab=DATRN[15:0]}
N 1760 1060 1620 1060 {lab=DATQ[15:0]}
N 1760 1100 1620 1100 {lab=DATQN[15:0]}
