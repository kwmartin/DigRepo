## Regenerating a schematic cell's Verilog in ver_lib

Cells whose symbol sets `verilog_netlist=true` (MTCH4, CNTRM8, CLA8, ...) get
their Verilog from xschem, split into `~/.xschem/verilogParse/ver_lib/<Cell>.v`.
Each such file starts with a `// sch_path:` header naming the schematic it
came from.

**Normally nothing needs doing.** Whenever `run_sim_ui.py` prepares a Verilog
run (startup, Run Simulation, Redo Ntlst) it re-netlists every cell whose
`.sch` or `.sym` is newer than its `ver_lib` file, then rebuilds the pipeline
output. The log shows:

    [ver_lib] MTCH4: MTCH4.sch, MTCH4.sym newer than MTCH4.v -- re-netlisting MTCH4.sch
    [ver_lib] Refreshed 1 module(s): MTCH4

To force it (for example for a cell no current testbench uses yet):

    cd ~/IC_Design/Testbenches/NgSpice/SimLib
    vy run_sim_ui.py --refresh-verilog MTCH4        # one or more cells
    vy run_sim_ui.py --refresh-verilog              # every stale cell

or, from verilogParse:

    cd ~/.xschem/verilogParse
    vy lib/module_index.py stale                    # report only
    vy lib/module_index.py refresh MTCH4            # re-netlist + rebuild

Both re-netlist with batch xschem (`xschem -b -x -q -n`, netlist type verilog,
output in `~/.xschem/simulations/ver_lib_refresh/`), split the result into
`ver_lib/` with `write_modules()`, and run the parse_verilog → parse_ast →
parse_mod pipeline for the refreshed cells.

Testbench start-up only rebuilds modules the current testbench reaches. Other
not-clean modules in `ver_lib/` are listed on one line as "left alone" rather
than failing on every start. A cell is built the first time a testbench uses it.

Details: `~/.xschem/verilogParse/PIPELINE.md`, section "Keeping `ver_lib/` in
step with its sources", and `~/.xschem/verilogParse/lib/ver_lib_refresh.py`.
