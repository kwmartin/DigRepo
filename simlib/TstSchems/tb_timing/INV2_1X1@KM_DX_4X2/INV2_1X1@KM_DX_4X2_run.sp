* INV2_1X1@KM_DX_4X2_TB testbench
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
.csparam __tstop__=250.0p
.inc INV2_1X1@KM_DX_4X2_TB.spice

VIN_N IN_N 0 PWL(0 0.8 99.500p 0.8 100.500p 0.0 149.500p 0.0 150.500p 0.8)
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save v(IN) v(out)
tran 0.5p $&__tstop__ 0 0.5p
write /home/martin/IC_Design/Testbenches/NgSpice/SimLib/TstSchems/tb_timing/INV2_1X1@KM_DX_4X2/INV2_1X1@KM_DX_4X2.raw
.endc

.end
