* TST_TER_3X2_CAL testbench
.option rseries=0.1m rshunt=1.0e10
.temp 53

.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc

.model limit5 limit(in_offset=0.0 gain=1.0 out_lower_limit=0.0
+ out_upper_limit='VDD' limit_range=0.05 fraction=FALSE)

.param
+ GNOISER=1
+ GAMMA=5e-9
+ F1='4*GAMMA'
+ J1='13*GAMMA'
+ JL='J1'
+ F2='40*GAMMA'
+ J2='40*GAMMA'
+ FCLK=1e+10
+ PER='1.0/FCLK'
+ TS='PER/80'
+ NA=1e-3
+ Vth=0.8
+ Vslope=1m
+ VDD=0.8
+ VSS=0.0
+ VDD_18=1.8
+ TR=1p
+ TF=1p
+ RESET_TM=20p
.csparam per='PER'
.csparam vpwr='VDD'
.csparam __tstop__=950.0p
.inc TST_TER_3X2_CAL.spice

VT T 0 PWL(0 0.0 324.500p 0.0 325.500p 0.8 424.500p 0.8 425.500p 0.0 524.500p 0.0 525.500p 0.8 624.500p 0.8 625.500p 0.0 724.500p 0.0 725.500p 0.8)
VR R 0 PWL(0 0.8 19.500p 0.8 20.500p 0.0 209.500p 0.0 210.500p 0.8 234.500p 0.8 235.500p 0.0 809.500p 0.0 810.500p 0.8 834.500p 0.8 835.500p 0.0)
VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save all
tran 0.5p $&__tstop__
write /tmp/tmpvj2xo56j/TST_TER_3X2_CAL.raw
.endc

.end
