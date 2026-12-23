* TST_JKR_4X2_CAL testbench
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
.csparam __tstop__=1950.0p
.inc TST_JKR_4X2_CAL.spice

VJ J 0 PWL(0 0.0 324.500p 0.0 325.500p 0.8 424.500p 0.8 425.500p 0.0 524.500p 0.0 525.500p 0.8 724.500p 0.8 725.500p 0.0 824.500p 0.0 825.500p 0.8 924.500p 0.8 925.500p 0.0 1124.500p 0.0 1125.500p 0.8 1324.500p 0.8 1325.500p 0.0 1424.500p 0.0 1425.500p 0.8 1624.500p 0.8 1625.500p 0.0 1724.500p 0.0 1725.500p 0.8)
VK K 0 PWL(0 0.0 424.500p 0.0 425.500p 0.8 524.500p 0.8 525.500p 0.0 624.500p 0.0 625.500p 0.8 724.500p 0.8 725.500p 0.0 824.500p 0.0 825.500p 0.8 924.500p 0.8 925.500p 0.0 1024.500p 0.0 1025.500p 0.8 1224.500p 0.8 1225.500p 0.0 1324.500p 0.0 1325.500p 0.8 1424.500p 0.8 1425.500p 0.0 1524.500p 0.0 1525.500p 0.8)
VR R 0 PWL(0 0.8 19.500p 0.8 20.500p 0.0 209.500p 0.0 210.500p 0.8 234.500p 0.8 235.500p 0.0 1809.500p 0.0 1810.500p 0.8 1834.500p 0.8 1835.500p 0.0)
VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save all
tran 0.5p $&__tstop__
write /tmp/tmp5ftw2fvg/TST_JKR_4X2_CAL.raw
.endc

.end
