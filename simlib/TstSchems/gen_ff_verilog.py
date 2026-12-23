import os
import yaml
from string import Template

setTmplt = lambda tmpl, dct : Template(tmpl).substitute(dct)

# --- Configuration ---
YAML_PATH = "TstSchems/ff_generation_list.yml"
ARCHIVE_DIR = "TstSchems/archived_verilog"
VER_LIB_DIR = os.path.expanduser("~/.xschem/verilogParse/ver_lib")
CANONICAL_LIB = os.path.expanduser("~/.xschem/std28_lib/diglib28_vl.v")

# Templates for string.Template: Verilog's $time is written $$time.
UNGATED_TPL = '''
module ${name} # ( parameter circuit = "sync") (${inputs}, QP, QN, VDD, VSS);
  input ${inputs}, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (${clk_pins} *> QP, QN) = (`${delay_macro}*`DLY_MLTPLY);
  endspecify

  assign L0_IN = ${next_state};

  initial begin
    STATE = ${init_state};
    CLKB = 0;
    chngs = 0;
  end

  always @(${clk_pin} or posedge ${async_reset})
    begin
      CLKB <= ${clk_pin};          // the clock buffer runs through INIT and reset too
      if ($$time < `INIT_TIME)
        STATE <= ${reset_val};
      else if (${async_reset})
        STATE <= ${reset_val};
      else
        begin
          if (!${clk_pin})
            begin
              if (STATE != L0_IN)
                begin
                  chngs = chngs + 1;
                  STATE <= L0_IN;
                end
            end
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
'''

GATED_TPL = '''
module ${gated_name} # ( parameter circuit = "sync") (${inputs}, QP, QN, VDD, VSS);
  input ${inputs}, VDD, VSS;
  output QP, QN;

  reg STATE;
  reg ENBL;
  reg CLKB;
  integer chngs;
  wire L0_IN;

  specify
    (${clk_pins} *> QP, QN) = (`${delay_macro}*`DLY_MLTPLY);
  endspecify

  assign L0_IN = ${next_state};

  initial begin
    STATE = ${init_state};
    ENBL = 0;
    CLKB = 0;
    chngs = 0;
  end

  always @(L0_IN or STATE)
    ENBL = (L0_IN != STATE);

  always @(${clk_pin} or ENBL)
    CLKB <= ${clk_pin} & ENBL;

  always @(negedge ${clk_pin} or posedge ${async_reset})
    begin
      if ($$time < `INIT_TIME)
        STATE <= ${reset_val};
      else if (${async_reset})
        STATE <= ${reset_val};
      else if (ENBL)
        begin
          chngs = chngs + 1;
          STATE <= L0_IN;
        end
    end

  assign QP = STATE;
  assign QN = ~STATE;
endmodule
'''

def get_clk_info(inputs):
    for pin in inputs:
        if pin in ['CP', 'CLK']:
            return pin, pin
    return inputs[-1], inputs[-1]

def generate_verilog(name, data):
    inputs_list = data['inputs']
    inputs_str = ", ".join(inputs_list)
    clk_pin, _ = get_clk_info(inputs_list)

    params = {
        'name': name,
        'inputs': inputs_str,
        'clk_pin': clk_pin,
        'clk_pins': inputs_str,
        'next_state': data['next_state'],
        'delay_macro': data['delay_macro'],
        'async_reset': data['async_reset'],
        'reset_val': data['reset_val'],
        # Initial STATE: literal reset_val for 0/1 (set cells start high);
        # wire-valued resets (e.g. D0) cannot seed an initial block — 0.
        'init_state': data['reset_val'] if isinstance(data['reset_val'], int) else 0,
    }

    # The twin's name is given in the YAML (docs/FlipFlopDev.md naming); a rule
    # derived from the name gave DLUR -> DLUER and left DUX/DLUX unchanged.
    gated_name = data['gated_name']
    params['gated_name'] = gated_name

    return setTmplt(UNGATED_TPL, params), setTmplt(GATED_TPL, params), gated_name

def main():
    with open(YAML_PATH, 'r') as f:
        config = yaml.safe_load(f)

    os.makedirs("tmp_gen", exist_ok=True)
    for name, data in config.items():
        print(f"Generating models for {name}...")
        try:
            ungated, gated, gated_name = generate_verilog(name, data)
            with open(f"tmp_gen/{name}.v", 'w') as f:
                f.write(ungated)
            with open(f"tmp_gen/{gated_name}.v", 'w') as f:
                f.write(gated)
            print(f"  - Ungated: tmp_gen/{name}.v")
            print(f"  - Gated:   tmp_gen/{gated_name}.v")
        except Exception as e:
            print(f"  Error generating {name}: {e}")

if __name__ == "__main__":
    main()
