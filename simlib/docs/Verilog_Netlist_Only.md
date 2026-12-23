## Xschem symbol properties for a verilog instance that is not included in spice netlist

type=primitive
spice_ignore=true
verilog_format="@MODEL #( .circuit( \"@circuit\\\" ) ) @name ( @pinlist );"
template="name=X1 spiceprefix=X circuit=sync MODEL=QD_BUS12"
generic_type="VDD=string VSS=string MODEL=string circuit=string"
extra="MODEL circuit"
verilog_sym_def="tcleval(`include \"[abs_sym_path qd_bus12.v]\")"