measure_dly_tmpl='''Measure script
.control
meas tran trise trig v(${nd}a) ${trig_rise}=3 val=0.4 targ v(${nd}b) rise=3 val=0.4
echo "trise = " $$&trise
meas tran tfall trig v(${nd}a) ${trig_fall}=3 val=0.4 targ v(${nd}b) fall=3 val=0.4
echo "tfall = " $$&tfall
let dly_${nd} = max(trise, tfall)
echo "${param} = " $$&dly_${nd}
echo "${param} = " $$&dly_${nd} >> results.txt
.endc
'''

ltch_dly_tmpl='''Measure script
.control
meas tran tm2 when v(cp)=0.4 fall=2
meas tran t2 trig at='tm2' targ v(${net0}) val=0.4 cross=2
echo "t2 = " $$&t2
meas tran tm3 when v(cp)=0.4 fall=3
meas tran t3 trig at='tm3' targ v(${net0}) val=0.4 cross=3
echo "t3 = " $$&t3
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

flp_dly_tmpl='''Measure script
.control
meas tran tm2 when v(cp)=0.4 fall=2
meas tran t2_1 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran t2_2 trig at='tm2' targ v(${net1}) val=0.4 cross=2
let t2 = max(t2_1, t2_2)
echo "t2 = " $$&t2
meas tran tm3 when v(cp)=0.4 fall=3
meas tran t3_1 trig at='tm3' targ v(${net0}) val=0.4 cross=3
meas tran t3_2 trig at='tm3' targ v(${net1}) val=0.4 cross=3
let t3 = max(t3_1, t3_2)
echo "t3 = " $$&t3
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''


schem_tmpl='''
* v {xschem version=3.4.7 file_version=1.2
* xschem is copyright 2022 Stefan Frederik Shippers
* converted from Viewdraw V51
}
G {}
K {}
V {}
S {}
E {}
N 980 690 1000 690 {lab=VDD,VSS}
N 980 670 1000 670 {lab=IN}
N 1060 670 1100 670 {lab=OUT}
N 1090 740 1110 740 {lab=VDD,VSS}
N 1170 720 1190 720 {lab=OUT2}
N 1080 670 1080 720 {lab=OUT}
N 1080 720 1110 720 {lab=OUT}
C {custom_devs/lab_pin2.sym} 980 690 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 980 670 0 0 {name=g2 lab=IN pinnumber=1}
C {custom_devs/lab1_pin.sym} 1100 670 0 1 {name=g3 lab=OUT pinnumber=1}
C {custom_devs/title.sym} 700 100 0 0 {name=l1 author="Kenneth Martin"}
C {diglib28/sym/${model1}.sym} 1000 640 0 0 {name=${name}}
C {diglib28/sym/${model2}.sym} 1110 690 0 0 {name=INV2}
C {custom_devs/lab_pin2.sym} 1090 740 0 0 {name=g1 lab=VDD,VSS pinnumber=1}
C {custom_devs/lab1_pin.sym} 1190 720 0 1 {name=g3 lab=OUT2 pinnumber=1}
'''

schem_tmpl2='''** sch_path: /home/martin/IC_Design/Testbenches/NgSpice/tst_inv/sch/TST_INV.sch
**.subckt TST_INV
XINV1 IN OUT VDD VSS INV12_1X1
XINVB[0] OUT OUT2 VDD VSS INV12_1X1
XINVB[1] OUT OUT2 VDD VSS INV12_1X1
${insert0}XINVB[2] OUT OUT2 VDD VSS INV12_1X1
${insert0}XINVB[3] OUT OUT2 VDD VSS INV12_1X1
${insert1}XINVB[4] OUT OUT2 VDD VSS INV12_1X1
${insert1}XINVB[5] OUT OUT2 VDD VSS INV12_1X1
${insert1}XINVB[6] OUT OUT2 VDD VSS INV12_1X1
${insert1}XINVB[7] OUT OUT2 VDD VSS INV12_1X1
**.ends

* expanding   symbol:  diglib28/sym/INV12_1X1.sym # of pins=3
** sym_path: /home/martin/.xschem/std28_lib/diglib28/sym/INV12_1X1.sym
** sch_path: /home/martin/.xschem/xschem_library/../std28_lib/diglib28/sch/INV12_1X1.sch
.subckt INV12_1X1 IN OUT VDD VSS
*.ipin IN
*.opin OUT
*.ipin VDD,VSS
XTARY[0] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[1] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[2] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[3] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[4] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[5] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[6] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[7] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[8] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[9] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[10] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
XTARY[11] IN IN VSS VDD OUT VDD VSS KM_TRN_ARRY1_12
.ends


* expanding   symbol:  km_lib/sym/KM_TRN_ARRY1_12.sym # of pins=6
** sym_path: /home/martin/.xschem/std28_lib/km_lib/sym/KM_TRN_ARRY1_12.sym
** sch_path: /home/martin/.xschem/xschem_library/../std28_lib/km_lib/sch/KM_TRN_ARRY1_12.sch
.subckt KM_TRN_ARRY1_12 GN1 GP1 SN1 SP1 O VDDA VSSA
*.ipin GN1
*.ipin GP1
*.ipin VDDA,VSSA
*.iopin SP1
*.iopin SN1
*.iopin O
NMP1 O GP1 SP1 VDDA PMOS L='F1*1.0' W='F1*15' NF=1 AD='F1*J1*15' AS='F1*J1*15' PD='J1*2+F1*15' PS='J1*2+F1*15'
NMN1 O GN1 SN1 VSSA NMOS L='F1*1.0' W='F1*12' NF=1 AD='F1*J1*12' AS='F1*J1*12' PD='J1*2+F1*12' PS='J1*2+F1*12'
.ends

.end
'''

slew_tmpl='''
meas tran tslew trig v(in) val=0.08 rise=1 targ v(in) val=0.72 rise=1
let cin=1.5625e-6*tslew
echo "Cin = " $&cin
meas tran tslew trig v(out) val=0.72 fall=1 targ v(out) val=0.08 fall=1
meas tran t20 when v(out)=0.16 rise=1
meas tran t80 when v(out)=0.64 rise=1
let tau = ($&t80 - $&t20)*0.7215
let rdrv = $&tau/$&cin
echo "rdrv = " $&rdrv
'''

slew_inrise='''Measure script
.control
meas tran t1 when v(in)=0.72 fall=1
meas tran t2 when v(in)=0.08 fall=1
let tin_slew = $$&t2 - $$&t1
echo "tin_slew = " $$&tin_slew
let cin=1.5625e-3*$$&tin_slew/${m_in}
echo "cin = " $$&cin
meas tran t20 when v(out)=0.16 rise=1
meas tran t80 when v(out)=0.64 rise=1
let tau = ($$&t80 - $$&t20)*0.7215
let rdrv = $$&tau/($$&cin*${load}*${m_in})
echo "rdrv = " $$&rdrv
let tout_slew = $$&t80 - $$&t20
echo "tout_slew = " $$&tout_slew
.endc
'''

fall_input='''
VPR PR VSS 0
BIN IN PR I = { ${I0} * ( 0.5 * ( 1 - tanh( (0.01 - V(IN))/Vslope ) ) ) }
VSW SW 0 Pulse('VDD' 0 0 0 'TR' 9 10 1)
RBS IN VDD 1G
s1 IN VDD SW 0 switch1 ON
'''

rise_input='''
VPR VSS PR 0
BIN PR IN I = { ${I0} * ( 0.5 * ( 1 - tanh( (V(in)-Vth)/Vslope ) ) ) }
VSW_CNTL SW 0 Pulse('VDD' 0 0 0 'TR' 9 10 1)
RBS IN 0 1G
s1 0 IN SW 0 switch1 ON
'''

testbench_batch='''testbench
.option rseries = 0.1m rshunt = 1.0e10
*.options abstol=1e-15
*.INCLUDE param.inc

* model definitions:
.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc

.temp 53

.param
+ GNOISER=1
+ GAMMA=5e-9
+ F1='4*GAMMA'
+ J1='13*GAMMA'
+ JL='J1'
+ F2 = '40*GAMMA'
+ J2 = '40*GAMMA'
+ FCLK=10e9
+ PER='1.0/FCLK'
+ TS='PER/80'
+ NA=1e-3
+ I0=${I0}
+ Vth = 0.8
+ Vslope = 1m

.csparam per='PER'
.csparam ts='TS'

.param
+ VDD=0.8
+ VSS=0.0
+ VDD_18=1.8
+ TR=1p
+ TF=1p

* one voltage source per MOS terminal:
VDD_18 VDD_18 0 'VDD_18'
VDDA VDD 0 'VDD'
VSSA VSS 0 0

${source_lines}

.inc sch/TST_INV.spice

.model switch1 sw vt='VDD/2.0' vh=0 ron=1 roff=1G

.func ibin(x) = { I0*(0.5*(1 - tanh((Vth - Vslope - x)/Vslope))) }

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi

save v(in) v(out)
tran 0.1p 24p

write ${raw_file}
source ${measure_script}

.endc

.end
'''

testbench_tb='''* ${symbol_name} testbench
${options_lines}

.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc

.model limit5 limit(in_offset=0.0 gain=1.0 out_lower_limit=0.0
+ out_upper_limit='VDD' limit_range=0.05 fraction=FALSE)

${param_lines}
.csparam per='PER'
.csparam vpwr='VDD'
${analysis_csparams}
.inc ${symbol_name}.spice

${source_lines}

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
${set_lines}
${save_lines}
${analysis_cmd}
write ${raw_file}
.endc

.end
'''

testbench_drvr='''testbench
.option rseries = 0.1m rshunt = 1.0e10
*.options abstol=1e-15
*.INCLUDE param.inc

* model definitions:
.include ~/IC_Design/Testbenches/NgSpice/SimLib/TechCal/std28/std28_models.inc

.temp 53

.param
+ GNOISER=1
+ GAMMA=5e-9
+ F1='4*GAMMA'
+ J1='13*GAMMA'
+ JL='J1'
+ F2 = '40*GAMMA'
+ J2 = '40*GAMMA'
+ FCLK=10e9
+ PER='1.0/FCLK'
+ TS='PER/80'
+ NA=1e-3
+ I0=${I0}
+ Vth = 0.8
+ Vslope = 1m

.csparam per='PER'
.csparam ts='TS'

.param
+ VDD=0.8
+ VSS=0.0
+ VDD_18=1.8
+ TR=1p
+ TF=1p

* one voltage source per MOS terminal:
VDD_18 VDD_18 0 'VDD_18'
VDDA VDD 0 'VDD'
VSSA VSS 0 0

${source_lines}

.inc sch/TST_INV.spice

.model limit5 limit(in_offset=0.0 gain=1.0 out_lower_limit=0.0
+ out_upper_limit='VDD' limit_range=0.05 fraction=FALSE)

.model switch1 sw vt='VDD/2.0' vh=0 ron=1 roff=1G

.func ibin(x) = { I0*(0.5*(1 - tanh((Vth - Vslope - x)/Vslope))) }

.control
pre_osdi /home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi
*
set xbrushwidth=3

tran 0.1p 24p

set circ = sch/testbench.sp

plot in out
plot VPR#branch

.endc

.end
'''

# In a DigRepo copy: the copy's own transistor models and libraries (lib/folders.py)
from lib.folders import in_digrepo, local_text  # noqa: E402
if in_digrepo:
    for _name, _text in list(globals().items()):
        if isinstance(_text, str) and not _name.startswith('_'):
            globals()[_name] = local_text(_text)
