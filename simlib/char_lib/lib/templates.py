# Measurement templates for gate delay characterization.
# Used by make_ng_scripts.py to generate per-cell .scp files.
#
# cross=3 / cross=4 captures two consecutive transitions (works for both
# inverting and non-inverting gates without needing a separate invert flag).

# Single-ended combinational: trigger and target both at 0.4 V
meas_dly_tmpl = '''\
Measure script
.control
meas tran ${name}1 trig v(${net0}) cross=3 val=0.4 targ v(${net1}) cross=3 val=0.4
meas tran ${name}2 trig v(${net0}) cross=4 val=0.4 targ v(${net1}) cross=4 val=0.4
let ${name} = max(${name}1, ${name}2)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Differential combinational: trigger and target on v(Xp)-v(Xn) crossing 0
diff_dly_tmpl = '''\
Measure script
.control
let v${net0}_diff = v(${net0}p) - v(${net0}n)
let v${net1}_diff = v(${net1}p) - v(${net1}n)
meas tran ${name}1 trig v${net0}_diff cross=3 val=0.0 targ v${net1}_diff cross=3 val=0.0
meas tran ${name}2 trig v${net0}_diff cross=4 val=0.0 targ v${net1}_diff cross=4 val=0.0
let ${name} = max(${name}1, ${name}2)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Sequential - single-ended clock (CLK at 0.4 V falling edge), two Q outputs
flp_se2_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(clk)=0.4 fall=2
meas tran t2_1 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran t2_2 trig at='tm2' targ v(${net1}) val=0.4 cross=2
let t2 = max(t2_1, t2_2)
meas tran tm3 when v(clk)=0.4 fall=3
meas tran t3_1 trig at='tm3' targ v(${net0}) val=0.4 cross=3
meas tran t3_2 trig at='tm3' targ v(${net1}) val=0.4 cross=3
let t3 = max(t3_1, t3_2)
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Sequential - single-ended clock, single Q output
flp_se1_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(clk)=0.4 fall=2
meas tran t2 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran tm3 when v(clk)=0.4 fall=3
meas tran t3 trig at='tm3' targ v(${net0}) val=0.4 cross=3
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Sequential - differential clock CP/CN (crossing point), two Q outputs
flp_diff2_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(cp)=v(cn) fall=2
meas tran t2_1 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran t2_2 trig at='tm2' targ v(${net1}) val=0.4 cross=2
let t2 = max(t2_1, t2_2)
meas tran tm3 when v(cp)=v(cn) fall=3
meas tran t3_1 trig at='tm3' targ v(${net0}) val=0.4 cross=3
meas tran t3_2 trig at='tm3' targ v(${net1}) val=0.4 cross=3
let t3 = max(t3_1, t3_2)
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Sequential - differential clock CP/CN, single Q output
flp_diff1_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(cp)=v(cn) fall=2
meas tran t2 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran tm3 when v(cp)=v(cn) fall=3
meas tran t3 trig at='tm3' targ v(${net0}) val=0.4 cross=3
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

# Sequential - differential clock CLKP/CLKN (used by DFF_R_4X1 family)
flp_clkpn2_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(clkp)=v(clkn) fall=2
meas tran t2_1 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran t2_2 trig at='tm2' targ v(${net1}) val=0.4 cross=2
let t2 = max(t2_1, t2_2)
meas tran tm3 when v(clkp)=v(clkn) fall=3
meas tran t3_1 trig at='tm3' targ v(${net0}) val=0.4 cross=3
meas tran t3_2 trig at='tm3' targ v(${net1}) val=0.4 cross=3
let t3 = max(t3_1, t3_2)
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''

flp_clkpn1_c2q_tmpl = '''\
Measure script
.control
meas tran tm2 when v(clkp)=v(clkn) fall=2
meas tran t2 trig at='tm2' targ v(${net0}) val=0.4 cross=2
meas tran tm3 when v(clkp)=v(clkn) fall=3
meas tran t3 trig at='tm3' targ v(${net0}) val=0.4 cross=3
let ${name} = max(t2, t3)
echo "${name} = " $$&${name}
echo "${name} = " $$&${name} >> results.txt
.endc
'''
