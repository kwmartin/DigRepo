v {xschem version=3.4.7 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
N 340 180 340 200 {lab=S}
N 340 100 340 120 {lab=D}
N 340 100 380 100 {lab=D}
N 160 180 160 200 {lab=S}
N 100 130 120 130 {lab=G}
N 260 280 260 300 {lab=S}
N 160 100 160 120 {lab=RNS}
N 160 100 260 100 {lab=RNS}
N 260 100 260 120 {lab=RNS}
N 260 200 260 220 {lab=S_}
C {devices/iopin.sym} 35 0 0 0 {name=g0 lab=D  sim_pinnumber=1}
C {devices/iopin.sym} 35 20 0 0 {name=g1 lab=G  sim_pinnumber=2}
C {devices/iopin.sym} 35 40 0 0 {name=g2 lab=S  sim_pinnumber=3}
C {custom_devs/lab_pin2.sym} 340 200 0 1 {name=g10 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 380 100 0 1 {name=g9 lab=D pinnumber=1}
C {custom_devs/bsource.sym} 340 150 0 0 {name=B1 VAR=I FUNC="(R*I(V1))^2*0.025"}
C {custom_devs/lab_pin2.sym} 160 200 0 1 {name=g7 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 100 130 0 0 {name=g1 lab=G pinnumber=1}
C {custom_devs/lab_pin2.sym} 260 300 0 1 {name=g10 lab=S pinnumber=1}
C {custom_devs/lab1_wire.sym} 190 100 0 0 {name=l2 sig_type=std_logic lab=RNS}
C {devices/vsource.sym} 260 250 0 0 {name=V1 value=0}
C {custom_devs/lab_wire3.sym} 260 210 0 0 {name=l3 sig_type=std_logic lab=S_}
C {spice/sym/RES.sym} 280 120 1 0 {name=R1 VALUE='R'}
C {devices/vcvs.sym} 160 150 0 0 {name=E1 FUNC="\{V(G,S)*1.0\}"}
