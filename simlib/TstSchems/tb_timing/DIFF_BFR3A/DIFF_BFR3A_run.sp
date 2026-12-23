* DIFF_BFR3A_TB testbench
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
.csparam __tstop__=2100.0p
.inc DIFF_BFR3A_TB.spice

VD D 0 PWL(0 0.0 124.500p 0.0 125.500p 0.0 224.500p 0.0 225.500p 0.8 324.500p 0.8 325.500p 0.0 424.500p 0.0 425.500p 0.8 524.500p 0.8 525.500p 0.0 624.500p 0.0 625.500p 0.8 724.500p 0.8 725.500p 0.0 824.500p 0.0 825.500p 0.8 924.500p 0.8 925.500p 0.0 1024.500p 0.0 1025.500p 0.8 1124.500p 0.8 1125.500p 0.0 1224.500p 0.0 1225.500p 0.8 1324.500p 0.8 1325.500p 0.0 1424.500p 0.0 1425.500p 0.8 1524.500p 0.8 1525.500p 0.0 1624.500p 0.0 1625.500p 0.8 1724.500p 0.8 1725.500p 0.0 1824.500p 0.0 1825.500p 0.8 1924.500p 0.8 1925.500p 0.0)
VSN SN 0 PWL(0 0.0 19.500p 0.0 20.500p 0.8)
VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save v(clk) v(cp) v(cn) v(l1) v(outp) v(outn) v(dp) v(dn)
tran 0.5p $&__tstop__ 0 0.5p
write /home/martin/IC_Design/Testbenches/NgSpice/SimLib/TstSchems/tb_timing/DIFF_BFR3A/DIFF_BFR3A.raw
.endc

.end
