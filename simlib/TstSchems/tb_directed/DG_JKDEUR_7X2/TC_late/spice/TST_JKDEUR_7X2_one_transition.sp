* TST_JKDEUR_7X2: ONE failing TC_late transition (manual investigation, 2026-10-22)
* R resets the state to 0; at 125 ps U=1, L=1, LI(D)=0, J=1, K=0 (hold 0);
* at 256 ps (56 ps after the 200 ps edge) L falls: L0_IN -> J = 1, so the
* state must become 1 at the 300 ps edge. Measured: MX2 (master D) falls at
* ~284 ps, E rises ~293 ps, CP does not pulse before CLK falls at 300.5 ps;
* CP opens only at ~361 ps, QP rises ~439 ps: one cycle late.
* Nodes: v(xff.mx2) v(xff.e) v(xff.cp) v(xff.cn) v(xff.l0) v(xff.l1) v(qp)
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
.csparam __tstop__=450.0p
.inc TST_JKDEUR_7X2.spice

VU U 0 PWL(0 0.0 124.500p 0.0 125.500p 0.8)
VL L 0 PWL(0 0.0 124.500p 0.0 125.500p 0.8 255.500p 0.8 256.500p 0.0)
VD LI 0 PWL(0 0.0 124.500p 0.0 125.500p 0.0)
VJ J 0 PWL(0 0.0 124.500p 0.0 125.500p 0.8)
VK K 0 PWL(0 0.0 124.500p 0.0 125.500p 0.0)
VR R 0 PWL(0 0.8 19.500p 0.8 20.500p 0.0)
VCLK CLK 0 PULSE('VDD' 0 0 'TR' 'TF' '0.5*PER - TR' 'PER')
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
save all
tran 0.5p $&__tstop__
write TST_JKDEUR_7X2_one_transition.raw
.endc

.end
