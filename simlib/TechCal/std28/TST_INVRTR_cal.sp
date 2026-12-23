* TST_INVRTR calibration for std28 (docs/StaticAnalysis_101.md section 1).
* Written by SimLib/tech_calibrate.py from TechCal/std28/tech.yml on 2026-12-02;
* runs directly:  cd TechCal/std28 && ngspice -b TST_INVRTR_cal.sp
*
* sim 1: INV0 edges 1 ps, IDL_INV1 IR = IF = 75u.
*        TR0, TF0 = 10-90 % rise / fall of NV1 (INV2_1X1 driving INV4_1X1 + 2f).
* sim 2: INV0 edges TR0 (rising) / TF0 (falling).
*        IR, IF   = values giving NV3 (IDL_INV1 driving INV4_1X1 + 2f)
*                   10-90 % times equal to TR0, TF0. The IDL edge time is
*                   inversely proportional to its current and independent of its
*                   input slope: IR rises its output, IF falls it.
*        c_w      = INV4_1X1 input capacitance per unit width: the charge the IDL
*                   output delivers on its rising edge, / VDD, minus the wiring,
*                   / 108 (INV4_1X1 input width).
* sim 3: the new IR, IF; NV3's edges should equal TR0, TF0.
.option rseries=0.1m rshunt=1.0e10
.temp 53

.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc

.param
+ GNOISER=1
+ GAMMA=5e-9
+ F1='4*GAMMA'
+ J1='13*GAMMA'
+ JL='J1'
+ F2='40*GAMMA'
+ J2='40*GAMMA'
+ VSS=0.0
+ VDD=0.8
+ TRIN=1p
+ TFIN=1p
+ IRP=75u
+ IFP=75u
+ CWIRE=2f

.inc TST_INVRTR_subckts.spice

* top level, from xschem's netlist of ~/.xschem/std28_lib/km_tb_lib/sch/TST_INVRTR.sch
XINV_1 INV0 NV1 VDD VSS INV2_1X1
XINV_2 NV1 NV2 VDD VSS INV4_1X1
C2 NV2 VSS 8F
XINV_3 NV3 NV4 VDD VSS INV4_1X1
C4 NV4 VSS 8F
C1 NV1 VSS 'CWIRE'
C3 NV3 VSS 'CWIRE'
XINV_IDL1 INV0 NV3 VDD VSS IDL_INV1 IR='IRP' IF='IFP' k=2
XX1 net1 net2 net3 net4 net5_1 net5_0 SE2DIFFb_1X2
XX2 net6 net7 net8 net9 net10_1 net10_0 SE2DIFF_1X2

* INV0 rises at 100p (edge TRIN), falls 200p later (edge TFIN)
VINV0 INV0 0 PULSE(0 'VDD' 100p 'TRIN' 'TFIN' 200p 1n)
VVDD VDD 0 'VDD'
VVSS VSS 0 0

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
set numdgt=6
let lo = 0.08
let hi = 0.72

* ---- sim 1
save v(nv1) v(nv3)
tran 0.1p 600p
meas tran tf0 TRIG v(nv1) VAL=hi FALL=1 TARG v(nv1) VAL=lo FALL=1
meas tran tr0 TRIG v(nv1) VAL=lo RISE=1 TARG v(nv1) VAL=hi RISE=1
echo "sim 1 (INV0 edges 1 ps): TR0 = $&tr0  TF0 = $&tf0"
* variables survive the new plots of the later runs; vectors do not
set r_tr0 = $&tr0
set r_tf0 = $&tf0

* ---- sim 2
alterparam trin = $&tr0
alterparam tfin = $&tf0
reset
save v(nv1) v(nv3) @b.xinv_idl1.blim[i]
tran 0.1p 600p
meas tran tf3 TRIG v(nv3) VAL=hi FALL=1 TARG v(nv3) VAL=lo FALL=1
meas tran tr3 TRIG v(nv3) VAL=lo RISE=1 TARG v(nv3) VAL=hi RISE=1
* the IDL output rises when INV0 falls: the charge it delivers
meas tran qrise INTEG @b.xinv_idl1.blim[i] FROM=295p TO=450p
let tr0v = $r_tr0
let tf0v = $r_tf0
let ir_new = 75u * tr3 / tr0v
let if_new = 75u * tf3 / tf0v
let c_total = abs(qrise) / 0.8
let c_load = c_total - 2f
let c_w = c_load / 108
echo "sim 2 (INV0 edges TR0/TF0): NV3 rise $&tr3 fall $&tf3 (at IR = IF = 75u)"
echo "   IR = $&ir_new   IF = $&if_new"
echo "   charge on the rise $&qrise C -> C(NV3) = $&c_total F, INV4_1X1 input = $&c_load F"
echo "   c_w = $&c_w F per unit width"
set r_ir = $&ir_new
set r_if = $&if_new
set r_cw = $&c_w

* ---- sim 3: check
alterparam irp = $&ir_new
alterparam ifp = $&if_new
reset
save v(nv3)
tran 0.1p 600p
meas tran tf3c TRIG v(nv3) VAL=hi FALL=1 TARG v(nv3) VAL=lo FALL=1
meas tran tr3c TRIG v(nv3) VAL=lo RISE=1 TARG v(nv3) VAL=hi RISE=1
echo "sim 3 (new IR, IF): NV3 rise $&tr3c fall $&tf3c ; target TR0 $r_tr0 TF0 $r_tf0"
set r_tr3c = $&tr3c
set r_tf3c = $&tf3c
echo "RESULT TR0 $r_tr0"
echo "RESULT TF0 $r_tf0"
echo "RESULT IR $r_ir"
echo "RESULT IF $r_if"
echo "RESULT c_w $r_cw"
echo "RESULT check_rise $r_tr3c"
echo "RESULT check_fall $r_tf3c"
.endc

.end
