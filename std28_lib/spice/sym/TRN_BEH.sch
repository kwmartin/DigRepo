v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 160 150 160 170 {lab=S}
N 200 160 200 180 {lab=S}
N 140 110 160 110 {lab=G}
N 280 180 280 200 {lab=S}
N 200 80 200 100 {lab=RNS}
N 200 80 280 80 {lab=RNS}
N 280 80 280 100 {lab=RNS}
N 400 160 400 180 {lab=S}
N 400 80 400 100 {lab=D}
N 400 80 440 80 {lab=D}
C {devices/iopin.sym} 35 0 0 0 {name=g0 lab=D  sim_pinnumber=1}
C {devices/iopin.sym} 35 20 0 0 {name=g1 lab=G  sim_pinnumber=2}
C {devices/iopin.sym} 35 40 0 0 {name=g2 lab=S  sim_pinnumber=3}
C {devices/vcvs.sym} 200 130 0 0 {name=EG value=1}
C {devices/cccs.sym} 400 130 0 0 {name=F1 vnam=EG value=-1}
C {custom_devs/lab_pin2.sym} 160 170 0 1 {name=g7 lab=S pinnumber=1}
C {custom_devs/lab_pin2.sym} 200 180 0 1 {name=g7 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 140 110 0 0 {name=g1 lab=G pinnumber=1}
C {spice/sym/RES.sym} 300 100 1 0 {name=RS GNOISE=100 VALUE='R'}
C {custom_devs/lab_pin2.sym} 280 200 0 1 {name=g10 lab=S pinnumber=1}
C {custom_devs/lab1_wire.sym} 230 80 0 0 {name=l1 sig_type=std_logic lab=RNS}
C {custom_devs/lab_pin2.sym} 400 180 0 1 {name=g10 lab=S pinnumber=1}
C {custom_devs/lab1_pin.sym} 440 80 0 1 {name=g9 lab=D pinnumber=1}
