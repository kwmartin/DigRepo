* MXN1_3X1_EXOR_TB testbench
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
.csparam __tstop__=1000.0p
.inc MXN1_3X1_EXOR_TB.spice

VS_N S_N 0 PWL(0 0.8 99.500p 0.8 100.500p 0.0 149.500p 0.0 150.500p 0.8 249.500p 0.8 250.500p 0.0 299.500p 0.0 300.500p 0.8 349.500p 0.8 350.500p 0.0 649.500p 0.0 650.500p 0.8)
VA_N A_N 0 PWL(0 0.8 49.500p 0.8 50.500p 0.0 199.500p 0.0 200.500p 0.8 399.500p 0.8 400.500p 0.0 449.500p 0.0 450.500p 0.8 549.500p 0.8 550.500p 0.0 599.500p 0.0 600.500p 0.8 799.500p 0.8 800.500p 0.0)
VB_N B_N 0 PWL(0 0.8 199.500p 0.8 200.500p 0.0 349.500p 0.0 350.500p 0.8 499.500p 0.8 500.500p 0.0 649.500p 0.0 650.500p 0.8 699.500p 0.8 700.500p 0.0 749.500p 0.0 750.500p 0.8 849.500p 0.8 850.500p 0.0 899.500p 0.0 900.500p 0.8)
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save v(S) v(A) v(B) v(out)
tran 0.5p $&__tstop__ 0 0.5p
write /home/martin/IC_Design/Testbenches/NgSpice/SimLib/TstSchems/tb_timing/MXN1_3X1_EXOR/MXN1_3X1_EXOR.raw
.endc

.end
