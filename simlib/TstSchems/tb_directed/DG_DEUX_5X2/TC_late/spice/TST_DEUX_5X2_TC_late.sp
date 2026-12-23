* TST_DEUX_5X2 testbench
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
.csparam __tstop__=1850.0p
.inc TST_DEUX_5X2.spice

VU U 0 PWL(0 0.0 355.500p 0.0 356.500p 0.8 655.500p 0.8 656.500p 0.0 755.500p 0.0 756.500p 0.8 1055.500p 0.8 1056.500p 0.0 1155.500p 0.0 1156.500p 0.8 1255.500p 0.8 1256.500p 0.0 1355.500p 0.0 1356.500p 0.8)
VD D 0 PWL(0 0.0 355.500p 0.0 356.500p 0.8 455.500p 0.8 456.500p 0.0 555.500p 0.0 556.500p 0.8 655.500p 0.8 656.500p 0.0 955.500p 0.0 956.500p 0.8 1155.500p 0.8 1156.500p 0.0 1255.500p 0.0 1256.500p 0.8 1555.500p 0.8 1556.500p 0.0 1655.500p 0.0 1656.500p 0.8)
VINIT INIT 0 PWL(0 0.8 19.500p 0.8 20.500p 0.0 209.500p 0.0 210.500p 0.8 234.500p 0.8 235.500p 0.0 1709.500p 0.0 1710.500p 0.8 1734.500p 0.8 1735.500p 0.0)
VD0 Q0 0 PWL(0 0.0)
VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save all
tran 0.5p $&__tstop__
write /tmp/tmpefp20ikg/TST_DEUX_5X2.raw
.endc

.end
