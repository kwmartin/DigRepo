import os
import re
import subprocess

# --- Configuration ---
XSCHEM_LIB_DIR = os.path.expanduser("~/.xschem/std28_lib/diglib28")
SCH_DIR = os.path.join(XSCHEM_LIB_DIR, "sch")
SYM_DIR = os.path.join(XSCHEM_LIB_DIR, "sym")
TB_SCH_DIR = "km_tb_lib/sch"

# Symbol Mapping
S2DIFF_STD = "S2DIFF_1X2.sym"
S2DIFF_GATED = "S2DIFFB_1X2.sym"
XOR_SYM = "EXOR1_2X1.sym"

def derive_gated_name(base_name):
    """Derives the gated name (e.g., JKR_4X2 -> JKER_4X2)."""
    pure_name = base_name.replace("DG_", "")
    if 'S' in pure_name:
        gated_pure = pure_name.replace('S', 'ES')
    elif 'R' in pure_name:
        gated_pure = pure_name.replace('R', 'ER')
    else:
        gated_pure = pure_name + "_E"
    return "DG_" + gated_pure

def transform_schematic_structural(base_name):
    """
    Performs a structural transformation of the .sch file.
    Logic:
    1. Find S2DIFF_1X2.
    2. Replace with S2DIFFB_1X2.
    3. Insert EXOR1_2X1 to generate internal ENBL.
    4. Connect EXOR inputs to L0 (Next State) and L1 (Current State).
    5. Connect EXOR output to the ENBL pin of S2DIFFB_1X2.
    """
    pure_base = base_name.replace("DG_", "")
    src_path = os.path.join(SCH_DIR, f"{pure_base}.sch")
    gated_name = derive_gated_name(base_name)
    pure_gated = gated_name.replace("DG_", "")
    dst_path = os.path.join(SCH_DIR, f"{pure_gated}.sch")

    if not os.path.exists(src_path):
        raise FileNotFoundError(f"Source schematic not found: {src_path}")

    with open(src_path, 'r') as f:
        lines = f.readlines()

    # 1. Identify coordinates and nets
    # Find clock driver (S2DIFF_1X2)
    driver_line_idx = -1
    driver_x, driver_y = 0, 0
    for i, line in enumerate(lines):
        if S2DIFF_STD in line:
            driver_line_idx = i
            # Format: C {path} X Y Rot Flip {attrs}
            parts = line.split()
            driver_x = int(parts[2])
            driver_y = int(parts[3])
            break

    if driver_line_idx == -1:
        raise ValueError("Could not find clock driver S2DIFF_1X2 in schematic")

    # 2. Identify Feed (L0) and State (L1) nets
    # Based on JKR_4X2.sch:
    # L0 is the feed node (line 28)
    # L1 is the output node (line 35)
    # We search for labs.
    l0_coords = None
    l1_coords = None
    for line in lines:
        if "{lab=L0}" in line:
            # N x1 y1 x2 y2 {lab=L0}
            parts = line.split()
            l0_coords = (int(parts[1]), int(parts[2]))
        if "{lab=L1}" in line:
            parts = line.split()
            l1_coords = (int(parts[1]), int(parts[2]))

    if not l0_coords or not l1_coords:
        # Fallback to common coordinates if not found
        l0_coords = (1000, 400)
        l1_coords = (1000, 600)

    # 3. Perform replacements
    new_lines = list(lines)

    # Swap Driver
    new_lines[driver_line_idx] = lines[driver_line_idx].replace(S2DIFF_STD, S2DIFF_GATED)

    # Insert XOR
    # Position XOR to the left of the clock driver
    xor_x, xor_y = driver_x - 100, driver_y

    # Add XOR component
    xor_comp = f"C {{diglib28/sym/{XOR_SYM}}} {xor_x} {xor_y} 0 0 {{name=GATING_XOR MODEL=DG_EXOR1_2X1}}\n"

    # Add Routing
    # Next State (L0) -> XOR input 1
    wire_l0 = f"N {l0_coords[0]} {l0_coords[1]} {xor_x} {xor_y} {{lab=L0}}\n"
    # Current State (L1) -> XOR input 2
    wire_l1 = f"N {l1_coords[0]} {l1_coords[1]} {xor_x} {xor_y + 20} {{lab=L1}}\n"
    # XOR output -> S2DIFFB_1X2 enable pin (usually mapped to a specific pin)
    wire_enbl = f"N {xor_x + 40} {xor_y} {driver_x} {driver_y} {{lab=ENBL}}\n"

    # Append changes
    new_lines.append("\n# --- Gating Structural Transformation ---\n")
    new_lines.append(xor_comp)
    new_lines.append(wire_l0)
    new_lines.append(wire_l1)
    new_lines.append(wire_enbl)

    with open(dst_path, 'w') as f:
        f.writelines(new_lines)

    print(f"Structurally transformed schematic: {dst_path}")
    return dst_path

def generate_gated_symbol(base_name, gated_name):
    """Generates the .sym file for the gated cell."""
    from TstSchems.lib.sym_gen import generate_sym
    pure_gated = gated_name.replace("DG_", "")

    # Base pinout (simplified for JKS/JKR)
    descriptor = {
        'name': pure_gated,
        'supply_type': 'digital',
        'pins': {
            'inputs': [
                {'name': 'CLK', 'pin_number': 1},
                {'name': 'J', 'pin_number': 2},
                {'name': 'K', 'pin_number': 3},
                #- Add other pins like S or R based on base_name
            ],
            'outputs': [
                {'name': 'QP', 'pin_number': 1},
                {'name': 'QN', 'pin_number': 2},
            ]
        }
    }

    # Fix pins based on base_name
    if "S" in base_name:
        descriptor['pins']['inputs'].append({'name': 'S', 'pin_number': 4})
    elif "R" in base_name:
        descriptor['pins']['inputs'].append({'name': 'R', 'pin_number': 4})

    sym_content = generate_sym(descriptor)
    dst_path = os.path.join(SYM_DIR, f"{pure_gated}.sym")
    with open(dst_path, 'w') as f:
        f.write(sym_content)
    print(f"Generated symbol: {dst_path}")

def generate_verilog_model(base_name, gated_name):
    """Generates behavioral model and inserts into library."""
    lib_path = os.path.expanduser("~/.xschem/verilogParse/lib/std28_lib/diglib28_vl.v")
    pure_base = base_name.replace("DG_", "")

    # Determine logic
    if "JKS" in pure_base:
        next_state = "STATE ? ~K : J"
        pins = "J,K,S,CP"
        trigger = "S"
        set_val = "1"
    elif "JKR" in pure_base:
        next_state = "STATE ? ~K : J"
        pins = "J,K,R,CP"
        trigger = "R"
        set_val = "0"
    else:
        next_state = "D"
        pins = "D,CP"
        trigger = "R"
        set_val = "0"

    model = f"""
`timescale 1ps/1fs
module {gated_name} #( parameter circuit = "sync") ({pins},QP,QN,VDD,VSS);
  input {pins},VDD,VSS;
  output QP,QN;
  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  assign L0_IN = {next_state};
  assign ENBL = (L0_IN != STATE);
  assign CLKB = CP & ENBL;

  initial begin
    STATE = 0;
    chngs = 0;
  end

  always @(negedge CLKB or posedge {trigger})
    begin
      if ($time < `INIT_TIME)
        STATE <= 0;
      else if ({trigger})
        STATE <= {set_val};
      else
        STATE <= L0_IN;
    end

  always @(negedge CLKB)
    if (STATE != L0_IN)
      chngs = chngs + 1;

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
"""
    try:
        with open(lib_path, 'r') as f:
            content = f.read()

        start_idx = content.find(f"module {base_name}")
        if start_idx == -1:
            insert_pos = len(content)
        else:
            end_idx = content.find("endmodule", start_idx)
            insert_pos = content.find("\n", end_idx) + 1

        with open(lib_path, 'w') as f:
            f.write(content[:insert_pos] + "\n" + model + "\n")
        print(f"Inserted Verilog model into {lib_path}")
    except Exception as e:
        print(f"Error in Verilog: {e}")

def main(base_name):
    gated_name = derive_gated_name(base_name)
    transform_schematic_structural(base_name)
    generate_gated_symbol(base_name, gated_name)
    generate_verilog_model(base_name, gated_name)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        sys.exit(1)
    main(sys.argv[1])
