# makeTB.py: make simple verilog testbench adding clock, input signals, and display nodes
# To Run: >vdb makeTB.py QD_DDFS5 with the testbench configured by /home/martin/.xschem/modules/QD_DDFS5.yml
import sys
import os
import argparse
import yaml
import json
import re
from string import Template
from math import *
import glob
from pathlib import Path

import lib.glbls as glbls

import logging
loggerDct = logging.root.manager.loggerDict
loggers = [logging.getLogger(name) for name in loggerDct]
for lggr in loggers:
  lggr.disable = True

logger = logging.getLogger('makeTB')
logger.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s %(levelname)s: %(lineno)d: %(filename)s::: %(message)s')
ch = logging.StreamHandler()
ch.setLevel(logging.DEBUG)
ch.setFormatter(formatter)
logger.addHandler(ch)
logger.propogate = False
lggr = logger.debug

import pprint
pppp = pprint.PrettyPrinter(indent=2)
def pr(obj):
    pppp.pprint(obj)

sp = lambda n : ' '*n
setTmpl = lambda tmpl, dct : Template(tmpl).substitute(dct) 

class PrettySafeLoader(getattr(yaml, 'CSafeLoader', yaml.SafeLoader)):   # C reader (libyaml), 2026-11-19
    def construct_python_tuple(self, node):
        return tuple(self.construct_sequence(node))

PrettySafeLoader.add_constructor(
    u'tag:yaml.org,2002:python/tuple',
    PrettySafeLoader.construct_python_tuple)

# SafeLoader's default bool resolver follows YAML 1.1 (on/off/yes/no/y/n all
# count as booleans), which turned DIFF_BFRE's output "ON" in SaveNds into
# True and crashed gen_save_code. Narrow it to YAML 1.2-style true/false
# only, as in lib/IOyaml.py, lib/glbls.py and SimLib/lib/glbls.py (this is a
# fourth copy of the same loader class).
PrettySafeLoader.yaml_implicit_resolvers = {
    k: [(tag, regexp) for tag, regexp in v if tag != 'tag:yaml.org,2002:bool']
    for k, v in PrettySafeLoader.yaml_implicit_resolvers.items()
}
PrettySafeLoader.add_implicit_resolver(
    'tag:yaml.org,2002:bool',
    re.compile(r'^(?:true|True|TRUE|false|False|FALSE)$'),
    list('tTfF'))

class NoAliasDumper(getattr(yaml, 'CSafeDumper', yaml.SafeDumper)):   # C writer, same output, 2026-11-19
    def ignore_aliases(self, data):
        return True

# All of the important templates are defined in lib.testBenchTmplts
from lib.testBenchTmplts import *

re1 = (r'\{ (\w+),(\w+)\}', r'\1, \2') # expand xschem { A,B} positional concat pairs to A, B
re2 = (r'^(.*)(\w+)\?(.*)\);', r'\1\2\3);') # remove '?' left from viewdraw schematics

def substitute_ln(ln, re1):
    ln2 = re.sub(re1[0], re1[1], ln)
    ln3 = re.sub(re2[0], re2[1], ln2)
    # ln4 = ln3.replace('{', '')
    # ln5 = ln4.replace('}', '')
    return ln3

def _build_fmt_vals(nd_list, include_time):
    fmt = '"'
    vals = ''
    if include_time:
        fmt += '%t'
        vals = '$realtime'
        space = '   '
    else:
        space = ' '
    for nd_spec in nd_list:
        nd = nd_spec['name']
        frmt = nd_spec['format']
        is_signed = frmt.lower() == 's'
        fmt += space + ('%d' if is_signed else f'%{frmt}')
        vals += (', ' if vals else '') + (f'$signed({nd})' if is_signed else nd)
        space = ' ' * len(nd)
    fmt += '"'
    return fmt, vals

def gen_display_code(input_spcs, dsplyFile):
    per = input_spcs['Constants'].get('PER', 0)
    dsplyIncr = input_spcs.get('DisplayIncr', per)
    dsplyNds = input_spcs.get('DisplayNds')
    if not dsplyIncr or not dsplyNds:
        lggr("Skipping Display Loop — no dsplyIncr/dsplyNds")
        return ''
    lggr("Adding Display Loop")
    hdrStr = '"    time     ' + ''.join(' ' + nd['name'] for nd in dsplyNds) + '"'
    fmtStr, vals = _build_fmt_vals(dsplyNds, include_time=True)
    dsplyLines = setTmpl(dsplyLinesTmplt, {'fmt': fmtStr, 'vals': vals})
    return setTmpl(displayLoop, {
        'displayFile': dsplyFile,
        'headerStr':   hdrStr,
        'dsplyIncr':   dsplyIncr,
        'dsplyLines':  dsplyLines,
    })

def gen_save_code(input_spcs, dsplyFile):
    per = input_spcs['Constants'].get('PER', 0)
    dsplyIncr = input_spcs.get('DisplayIncr', per)
    saveNds = input_spcs.get('SaveNds')
    if not saveNds:
        lggr("Skipping SaveNds — not configured")
        return ''
    lggr("Adding SaveNds section")
    fmtStr, vals = _build_fmt_vals(saveNds, include_time=False)
    dsplyLines = setTmpl(fdsplyLineTmplt, {'fmt': fmtStr, 'vals': vals})
    return setTmpl(saveLoop, {
        'displayFile': dsplyFile,
        'dsplyIncr':   dsplyIncr,
        'dsplyLines':  dsplyLines,
    })

def gen_time_spcs_code(input_spcs, hasClock):
    tmSpcs = input_spcs.get('TimeSpcs')
    if not tmSpcs:
        lggr("Skipping TimeSpcs — not configured")
        return ''
    lggr("Adding TimeSpcs section")
    # TimeSpcs may arrive from the waveform editor out of chronological order
    # (the editor preserves permanent entries then appends edited ones). Sort
    # by absolute time so the generated delta delays are always positive.
    sorted_tmSpcs = sorted(tmSpcs, key=lambda spc: parseTm(spc['tm']))
    lastTm = 0
    tmSpcLns = ''
    for spc in sorted_tmSpcs:
        spcTm = parseTm(spc['tm'])
        deltaTm = spcTm - lastTm
        spcStr = f'    #({deltaTm})\n'
        for vl in spc['vls']:
            spcStr += f'    {vl[0]}={parseVl(str(vl[1]))};\n'
        tmSpcLns += spcStr
        lastTm = spcTm
    if 'FinishTime' in input_spcs:
        endTime = parseTm(input_spcs['FinishTime'])
    elif hasClock:
        clk0 = input_spcs['Clock'][0]
        endTime = parseTm(clk0['per']) * clk0['nmbPers']
    else:
        endTime = parseTm('1*PER')
    return setTmpl(inSpcs, {
        'specLines': tmSpcLns[:-1],
        'endTime':   endTime - lastTm,
    })

def gen_code_loop(input_spcs):
    """Generate a for-loop block that steps a variable through a range.

    The CodeLoop spec supports two mutually exclusive modes:

    **var mode** — increments a named existing reg directly:

        CodeLoop:
          var:      RL_
          init:     0
          final:    256
          timeIncr: PER
          varIncr:  256

        Produces:
            integer cnt;
            initial begin
              RL_ = 0;
              for (cnt=0; cnt<256; cnt=cnt+1) begin
                RL_ = RL_ + 256;
                #<PER>;
              end
              $finish;
            end

    **concats mode** — declares `integer count`, drives a signal concatenation
    from it, and increments count. Useful for exhaustively stepping through all
    combinations of multiple input signals:

        CodeLoop:
          concats:  [sig_a, sig_b, sig_c]
          init:     0
          final:    8
          timeIncr: PER
          varIncr:  1

        Produces:
            integer count;
            assign {sig_a, sig_b, sig_c} = count;
            integer cnt;
            initial begin
              count = 0;
              for (cnt=0; cnt<8; cnt=cnt+1) begin
                count = count + 1;
                #<PER>;
              end
              $finish;
            end
    """
    vals = input_spcs.get('CodeLoop')
    if not vals:
        lggr("Skipping CodeLoop — not configured")
        return ''
    lggr("Adding CodeLoop section")
    concats = vals.get('concats')
    if concats is not None:
        return setTmpl(codeLoopConcat, {
            'concats':  ', '.join(concats),
            'varInit':  vals['init'],
            'nmbIters': vals['final'],
            'timeIncr': parseTm(vals['timeIncr']),
            'varIncr':  parseTm(vals['varIncr']),
        })
    return setTmpl(codeLoop, {
        'var':      vals['var'],
        'varInit':  vals['init'],
        'nmbIters': vals['final'],
        'timeIncr': parseTm(vals['timeIncr']),
        'varIncr':  parseTm(vals['varIncr']),
    })

def gen_code_block(input_spcs):
    blck = input_spcs.get('CodeBlock')
    if not blck:
        lggr("Skipping CodeBlock — not configured")
        return ''
    lggr("Adding CodeBlock section")
    lines = ['  ' + ln for ln in blck.split('\n')]
    return '\n' + '\n'.join(lines)

def gen_clk_code(input_spcs):
    clk_spcs = input_spcs.get('Clock')
    if not clk_spcs:
        lggr("Skipping Clock — no clock specs")
        return False, ''
    lggr("Adding Clock section")
    code = ''
    for clk in clk_spcs:
        per = parseTm(clk['per'])
        if 'nmbPers' not in clk:
            assert 'FinishTime' in input_spcs, 'Error: FinishTime not specified'
            clk['nmbPers'] = round(parseTm(input_spcs['FinishTime']) / per)
        code += setTmpl(clkTmplt, {
            'clkNm':   clk['clkNm'],
            'initVal': clk.get('initVal', 0),
            'halfPer': per / 2,
            # delay may be a PER expression (e.g. '1.5*PER') or a raw time
            'delay':   parseTm(clk.get('delay', 0)),
            'nmbPers': clk['nmbPers'],
        })
    return True, code

def parseTm(tm):
    rtrn = tm
    if isinstance(tm,str):
        input_spcs = glbls.input_spcs
        if tm in input_spcs['Constants']:
            rtrn = input_spcs['Constants'][tm]
        else:
            mtch1 = re.match(r'(\d+\.?\d*)\*(\w+)', str(tm))
            mtch2 = re.match(r'(\w+)\*(\d+\.?\d*)', str(tm))
            if mtch1:
                vl = f"{float(mtch1.group(1))*input_spcs['Constants'][mtch1.group(2)]}"
                rtrn = floor(float(vl))
            elif mtch2:
                vl = f"{float(mtch2.group(2))*input_spcs['Constants'][mtch2.group(1)]}"
                rtrn = floor(float(vl))
            else:
                rtrn = input_spcs['Constants']['PER']
    return rtrn

def parseVl(vl1):
    vl1 = str(vl1)
    # Python hex literal: 0x... → sized Verilog hex (width from bit_length)
    m_hex = re.match(r"^0[xX]([0-9a-fA-F]+)$", vl1)
    if m_hex:
        digits = m_hex.group(1).lstrip('0') or '0'      # 0x00 -> 1'h0: iverilog warns about 1'h00
        nbits  = max(1, int(digits, 16).bit_length())
        return f"{nbits}'h{digits}"
    # Verilog-style <width><radix><digits> (e.g. 34d1073741824 or 8hFF)
    mtch1 = re.match(r'(\d+)([h,d,o,b,H,D,O,B,s,S])([a-f,A-F,0-9]+)', vl1)
    if mtch1:
        if mtch1.group(2) in ('s', 'S'):
            return '$signed(' + mtch1.group(1) + "'" + 'd' + mtch1.group(3) + ')'
        return mtch1.group(1) + "'" + mtch1.group(2) + mtch1.group(3)
    return vl1

def _normalize_specs(spcs, module_name):
    """Coerce old wave_edit.py YAML format to the format makeTB expects."""
    if 'module' not in spcs:
        spcs['module'] = module_name
    constants = spcs.get('Constants', {})
    if isinstance(constants, list):
        spcs['Constants'] = {str(item[0]): item[1] for item in constants}
    return spcs


PWR_LIB = Path(__file__).resolve().parent / 'lib' / 'pwr_lib' / 'pwr_diglib28_vl.v'
# The change counter of --count-power (Rust crate TwosCmplt_Lib, src/bin/vcd_count.rs); $VCD_COUNT_BIN overrides.
VCD_COUNT_BIN = os.environ.get('VCD_COUNT_BIN',
                               '/home/Dropbox/programming/Rust/TwosCmplt_Lib/target/release/vcd_count')


def swap_power_models(inCmds, power_models):
    """Swap the listed diglib28_vl.v modules for their power models.

    iverilog parses a -l library file whole, so a second module of the same
    name is a redeclaration error. Instead, write a copy of diglib28_vl.v
    without the listed modules into sim_dir and use it in place of the
    original, followed by pwr_lib/pwr_diglib28_vl.v, whose models are
    enabled by `define PWR_<CELL> in the TB header (see main()). The
    original library is never modified. Returns the new in_files text.
    """
    src = glbls.std28_lib + 'diglib28_vl.v'
    text = Path(src).read_text()
    ver_lib = Path(__file__).resolve().parent / 'ver_lib'
    for mod in power_models:
        pat = re.compile(r'^module\s+%s\b.*?^\s*endmodule\b[^\n]*\n' % re.escape(mod),
                         re.M | re.S)
        text, n = pat.subn(f'// {mod}: replaced by its power model in {PWR_LIB.name}\n', text)
        # A ver_lib cell (KM_MXB4_3X1) needs no removal: iverilog takes a
        # module defined in a -l file over one in a -y directory, so the
        # power model is used and ver_lib/<mod>.v is never read. A custom gate
        # (AB_AC_BC, 2026-11-20) is removed from the cstm_diglib28_vl.v copy below.
        cstm_text = Path(glbls.std28_lib + 'cstm_diglib28_vl.v').read_text()
        in_cstm = len(pat.findall(cstm_text)) == 1
        assert n == 1 or (n == 0 and ((ver_lib / f'{mod}.v').exists() or in_cstm)), \
            f'power model swap: module {mod} not found once in {src}, cstm_diglib28_vl.v, nor in {ver_lib}'
        assert f'`ifdef PWR_{mod}' in PWR_LIB.read_text(), \
            f'power model swap: no PWR_{mod} block in {PWR_LIB}'
    copy = glbls.sim_dir + 'diglib28_vl_pwr.v'
    Path(copy).write_text(text)
    lggr("Power models %s: library copy %s + %s", power_models, copy, PWR_LIB)
    old = '-l ' + src + '\n'
    assert old in inCmds, f'power model swap: no "-l {src}" line in in_files'
    inCmds = inCmds.replace(old, f'-l {copy}\n-l {PWR_LIB}\n')
    # Custom-gate models (KM_MXB4_3X1, 2026-11-17) live in cstm_diglib28_vl.v, another -l file
    # parsed whole: give it a copy without the power-modelled modules too (designer, 2026-11-18).
    cstm = glbls.std28_lib + 'cstm_diglib28_vl.v'
    old = '-l ' + cstm + '\n'
    if old in inCmds:
        ctext, removed = Path(cstm).read_text(), 0
        for mod in power_models:
            pat = re.compile(r'^module\s+%s\b.*?^\s*endmodule\b[^\n]*\n' % re.escape(mod),
                             re.M | re.S)
            ctext, n = pat.subn(f'// {mod}: replaced by its power model in {PWR_LIB.name}\n', ctext)
            removed += n
        if removed:
            ccopy = glbls.sim_dir + 'cstm_diglib28_vl_pwr.v'
            Path(ccopy).write_text(ctext)
            lggr("Power models: library copy %s", ccopy)
            inCmds = inCmds.replace(old, f'-l {ccopy}\n')
    return inCmds


def extra_verilog() -> str:
    """One line per general-purpose module file (REGS, ROM) that this computer has; a DigRepo clone has none."""
    if (Path(__file__).resolve().parent.parent / 'simlib' / 'lib' / 'folders.py').is_file():
        return ''               # in a clone, also on the designer's computer: only the clone's own files
    files = ('/home/martin/IC_Design/Verilog/REGS.v', '/home/martin/IC_Design/Verilog/rom_lu.v')
    return ''.join(f + '\n' for f in files if os.path.exists(f))


def start_record(module, net_lst, power_models, saved, count):
    """The yml file of this run, written before the simulator starts (lib/sim_run.py, docs/sim_run.md)."""
    from lib import sim_run
    spec = Path(glbls.input_spcs_file)
    own = os.environ.get('VERILOG_SPECS_DIR')        # <project>/VerilogSpecs, set by SimLib
    folder = Path(own).resolve().parent if own else Path(glbls.sim_dir)
    mems = [Path(getattr(glbls, 'mem_dir', glbls.sim_dir)) / m for m in sorted(set(re.findall(r'"([^"/]+\.mem)"', net_lst)))]
    tools = {'iverilog': sim_run.program(['iverilog', '-V']), 'vvp': sim_run.program(['vvp', '-V']),
             'compile': 'iverilog -g2012 -gspecify'}
    return sim_run.start(
        folder, module, 'iVerilog', inputs=sim_run.inputs(spec),
        circuit=[{'file': f'TB_{module}.v', 'path': glbls.sim_dir + f'TB_{module}.v', 'checksum': sim_run.verilog_sha(net_lst)}]
                + [sim_run.file_entry(m) for m in mems if m.is_file()],
        settings={'power_models': sorted(power_models), 'saved_signals': sorted(saved), 'count_power': count,
                  'printed_signals': [n.get('name', '') if isinstance(n, dict) else n for n in glbls.input_spcs.get('SaveNds') or []]}, tools=tools)


def finish_record(run, module, net_lst, ok):
    """Complete the run's file with the model files that iverilog read, the times and the recorder files."""
    from lib import sim_run
    listed = Path(glbls.sim_dir + module.lower() + '_tb.files')
    files = sorted(set(listed.read_text().split('\n')) - {''}) if listed.is_file() and listed.stat().st_mtime >= run['since'] else []
    files = [f for f in files if Path(f).name != module + '_tb.v']
    texts = {f: Path(f).read_text(errors='replace') for f in files}
    models = []
    for f in files:
        entry = sim_run.file_entry(f, 'verilog')
        if f in extra_verilog().split():             # always given to iverilog: does anything place one of its modules?
            names = re.findall(r'^\s*module\s+(\w+)', texts[f], re.M)
            rest = net_lst + ''.join(t for g, t in texts.items() if g != f)
            entry['used'] = any(re.search(rf'\b{n}\b', rest) for n in names)
        models.append(entry)
    sim_run.finish(run, ok, Path(glbls.sim_dir).glob('*.dat'), models=models)


def main(tst_bnch, power_models=(), dump=(), no_run=False, count_dir=None, count_frame=16.0, count_start=0.0):
    if not __name__ == '__main__':
        sys.argv = [os.path.basename(__file__)]

    #with open(glbls.input_spcs_file, 'r') as infp:
    base_name = os.path.splitext(os.path.basename(tst_bnch))[0]
    glbls.base_name = base_name

    glbls.input_spcs_file = glbls.iverilog_specs_dir + base_name + '.yml'
    lggr("=== makeTB start  module=%s", base_name)
    lggr("  specs   : %s", glbls.input_spcs_file)
    lggr("  sim_dir : %s", glbls.sim_dir)
    lggr("Reading specs: %s", glbls.input_spcs_file)
    with open(glbls.input_spcs_file, 'r') as infp:
        input_spcs = yaml.load(infp, Loader=PrettySafeLoader)
        input_spcs = _normalize_specs(input_spcs, base_name)
        glbls.input_spcs = input_spcs
    lggr("  FinishTime=%s  clocks=%s",
         input_spcs.get('FinishTime', '<none>'),
         [c.get('clkNm', '?') for c in input_spcs.get('Clock', [])])

    lib_dir = glbls.lib_dir

    module = base_name
    assert input_spcs['module'] == module, \
        f"yml module '{input_spcs['module']}' != argument '{module}'"

    if 'PER' in input_spcs['Constants']:
        per = input_spcs['Constants']['PER']
        input_spcs['Constants'].setdefault('HLF_PER', per // 2)
        input_spcs['Constants'].setdefault('TWO_PER', 2 * per)

    inFile    = input_spcs.get('inFile',     'TB_' + module + '.v')
    vcdFile   = input_spcs.get('vcdFile',    module.lower() + '_tb.vcd')
    dsplyFile = input_spcs.get('Displayfile', module + '.out')
    dumpModule = input_spcs.get('DumpModule', 'TB_' + module)
    keep = list(dump) or [dumpModule]
    if count_dir:
        # --count-power: the whole testbench goes into the counter; the scopes and signals of --dump (all when
        # none) are kept in the VCD for the viewer.
        dump = ()
    if dump:
        # --dump: only these scopes (all levels below) and signals go into the VCD
        # (SimLib Simulation -> Save Only Displayed & Probed Nodes, designer 2026-12-07).
        dumpModule = ', '.join(dump)
        lggr("Dumping only: %s", dumpModule)

    inputNetLst = glbls.sim_dir + inFile
    lggr("Reading TB template: %s", inputNetLst)
    with open(inputNetLst, 'r') as infp:
        net_lst_orig = infp.read()

    dct = {"ntLstDir": glbls.sim_dir,
           "projDir":  glbls.proj_dir,
           "verLib":   glbls.std28_lib,
           "libDir":   lib_dir,
           "instDir":  str(glbls.INSTALL_DIR) + '/',
           "cellLib":  glbls.ver_lib,
           "extraVerilog": extra_verilog(),
           "base":     module}

    inCmds = setTmpl(inCmd, dct)
    if power_models:
        inCmds = swap_power_models(inCmds, power_models)
    inCmdFile = glbls.sim_dir + 'in_files'
    lggr("Writing simulator command file: %s", inCmdFile)
    with open(inCmdFile, 'w') as fp:
        fp.write(inCmds)

    # tst_bnch_code = modDef
    tst_bnch_code = ''

    hasClock, clk_code = gen_clk_code(input_spcs)
    tst_bnch_code += clk_code

    tst_bnch_code += gen_display_code(input_spcs, dsplyFile)
    tst_bnch_code += gen_save_code(input_spcs, dsplyFile)

    dct = {
        "vcdFile": vcdFile,
        "dumpModule": dumpModule,
    }
    code = setTmpl(dumpBlk, dct)
    tst_bnch_code = tst_bnch_code + code

    tst_bnch_code += gen_time_spcs_code(input_spcs, hasClock)
    tst_bnch_code += gen_code_loop(input_spcs)
    tst_bnch_code += gen_code_block(input_spcs)

    # Add tst_bnch_code to test bench
    tb_hdr = ''
    for key,val in input_spcs['Constants'].items():
        tb_hdr = tb_hdr + '`define ' + key + ' ' + str(val) + '\n'
    for mod in power_models:
        tb_hdr = tb_hdr + '`define PWR_' + mod + '\n'

    # Pairs of bus bits, { SP[0],SN[0]}, which re1 below leaves whole: split where the
    # cell has two separate 1-bit ports (lib/utils.py split_bit_pairs, 2026-12-17).
    from lib.utils import split_netlist_pairs
    nt_lst_lns = split_netlist_pairs(net_lst_orig).split('\n')
    trnsfrmd_lns = []
    for ln in nt_lst_lns:
        ln2 = substitute_ln(ln, re1)
        trnsfrmd_lns.append(ln2)
    net_lst = '\n'.join(trnsfrmd_lns)

    # Verilog system functions ($signed, $display, ...) in the netlist are not
    # placeholders: double every '$' except ${TB_HEADER} and ${TB_BODY}.
    net_lst = re.sub(r'\$(?!\{?TB_(?:HEADER|BODY)\b)', '$$', net_lst)
    tb_str = setTmpl(net_lst, {'TB_HEADER': tb_hdr, 'TB_BODY': tst_bnch_code})
    mem_dir = getattr(glbls, 'mem_dir', glbls.sim_dir)
    tb_str = re.sub(r'"([^"/]+\.mem)"', lambda m: f'"{mem_dir}{m.group(1)}"', tb_str)

    # xschem declares buses high-to-low but keeps an ascending label such as
    # CLP[0:7] in the port connection; iverilog rejects it (lib/part_select_fix.py).
    from lib.part_select_fix import fix_reversed_part_selects
    tb_str, _rev = fix_reversed_part_selects(tb_str)
    if _rev:
        print('makeTB: reversed part-selects rewritten bit by bit: ' + ', '.join(_rev))

    out_file = glbls.sim_dir + module + '_tb.v'
    lggr("Writing testbench: %s", out_file)
    with open(out_file, 'w') as outfp:
        outfp.write(tb_str)

    if no_run:      # the testbench only (CarrySave tools/arch_run.py, Arch Sim: it reads <bench>_tb.v)
        return
    if count_dir:
        keep_file = glbls.sim_dir + glbls.base_name.lower() + '_tb.keep'
        Path(keep_file).write_text('\n'.join(keep) + '\n')
        Path(count_dir).mkdir(parents=True, exist_ok=True)
        runCmd = setTmpl(runCountTmplt, {
            "in_files": inCmdFile, "base": glbls.base_name.lower(), "vcd_count": VCD_COUNT_BIN,
            "count_dir": str(count_dir), "per": input_spcs['Constants'].get('PER', 1000), "start": count_start,
            "frame": count_frame, "keep_file": keep_file})
        assert Path(VCD_COUNT_BIN).exists(), f'makeTB --count-power: no {VCD_COUNT_BIN} (cargo build --release)'
    else:
        runCmd = setTmpl(runTmplt, {"in_files": inCmdFile, "base": glbls.base_name.lower()})
    run = start_record(module, net_lst_orig, power_models, keep,
                       {'on': bool(count_dir), **({'frame_periods': count_frame, 'start_period': count_start} if count_dir else {})})
    print(runCmd)
    lggr("Executing: %s", runCmd)
    status = os.system(runCmd)
    finish_record(run, module, net_lst_orig, status == 0)
    if status != 0:
        # A failed compile or run must fail this process: SimLib's run_sim_ui
        # otherwise reports success and shows the previous VCD (TST_COEFF_MLTPLY,
        # 2026-11-22: CLP[0:7] compile error, 11-20 waveforms shown).
        print(f'makeTB: simulation command failed (status {status})', file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    import argparse
    _SCRIPT_DIR = Path(__file__).resolve().parent
    _SANDBOX_ROOT = _SCRIPT_DIR.parent / 'Sandbox'

    parser = argparse.ArgumentParser()
    parser.add_argument("test_bench", help="Specify base of testbench",
                        action="store")
    defOutFl = glbls.out_file
    parser.add_argument("-o", "--output",
        default=defOutFl, help="Directs the output to a netlist file of your choice")
    parser.add_argument("--sandbox", action="store_true",
        help="Read specs/TB from ../Sandbox/{modules,simulations}/ instead of production dirs")
    parser.add_argument("--power-models", default='',
        help="Comma-separated diglib28_vl.v or ver_lib modules to replace by their power models "
             "in lib/pwr_lib/pwr_diglib28_vl.v (e.g. FADDR_3X2)")
    parser.add_argument("--dump", default='',
        help="Comma-separated hierarchical scopes/signals to write to the VCD instead of the whole "
             "testbench (e.g. TB_TOP.TOP.DUT.X,TB_TOP.TOP.DUT.ADD1A)")
    parser.add_argument("--count-power", default='', metavar='DIR',
        help="count every net bit's changes during the run into DIR (Rust vcd_count, through a FIFO) instead of "
             "writing the whole VCD; the VCD then holds only the --dump scopes (SimLib lib/count_chngs.py)")
    parser.add_argument("--count-frame", type=float, default=16.0, help="periods per frame of counts (default 16)")
    parser.add_argument("--count-start", type=float, default=0.0, help="first frame edge, in periods (default 0)")
    parser.add_argument("--no-run", action="store_true",
        help="write the testbench only, do not run iverilog (Arch Sim)")
    args = parser.parse_args()
    glbls.out_file = args.output

    glbls.mem_dir = glbls.sim_dir   # .mem files always come from production sim_dir
    if args.sandbox:
        glbls.spcs_dir = str(_SANDBOX_ROOT / 'modules') + '/'
        glbls.sim_dir  = str(_SANDBOX_ROOT / 'simulations') + '/'
        print(f'[makeTB] SANDBOX mode — using {_SANDBOX_ROOT}')

    glbls.yml_spcs_file = args.test_bench + '.yml'
    glbls.input_spcs_file = glbls.spcs_dir + glbls.yml_spcs_file

    rtrnDir = os.getcwd()
    os.chdir(glbls.sim_dir)

    main(args.test_bench,
         [m.strip() for m in args.power_models.split(',') if m.strip()],
         [d.strip() for d in args.dump.split(',') if d.strip()], args.no_run,
         args.count_power or None, args.count_frame, args.count_start)
    os.chdir(rtrnDir)
