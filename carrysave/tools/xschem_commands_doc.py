"""Writes docs/xschem_commands.md: every Tcl command of xschem's installed manual, with the group, verdict and note of
tools/xschem_commands_doc.yaml. Run after every xschem update: a command new in the manual is listed as not yet classified (verdict ?) and
named on the screen, one gone from it too. --check: only says whether the installed xschem is the version the verdicts were made for.
Run from the CarrySave root: vy tools/xschem_commands_doc.py. Explained in docs/xschem_commands_doc.md."""
import argparse, collections, html, re, subprocess, sys, time
from pathlib import Path
from string import Template

import yaml

sys.path.insert(0, str(Path.cwd() / 'lib'))
import step_by_step as sbs

CFG = yaml.safe_load(Path(__file__).with_suffix('.yaml').read_text())
setTmplt = lambda tmpl, dct: Template(tmpl).substitute(dct)
T = CFG['texts']


def extract(manual):
    """The commands of the manual's command reference, in its order: [(syntax, [description lines])]. Each is an HTML list item
    <li><kbd>syntax</kbd></li> followed by <pre>description</pre>, after the anchor id="cmdref"."""
    text = Path(manual).read_text(errors='replace')
    text = text[text.index(CFG['start']):]
    found = re.findall(r'<li><kbd>([^<]*)</kbd></li><pre>(.*?)</pre>', text, re.S)
    entries = []
    for syntax, body in found:
        plain = html.unescape(re.sub(r'<[^>]+>', '', body))
        lines = [line.strip() for line in plain.splitlines() if line.strip()]
        entries.append((html.unescape(syntax).strip(), lines))
    n_found = len(entries)
    first = entries[0][0] if entries else None
    return entries


def classify(entries):
    """Each command with its group and (verdict, note) from the YAML: {name: (group, verdict, note)}; a command the YAML lacks gets the
    group 'unclassified' and verdict '?'. Also the names new in the manual and those gone from it."""
    known = {}
    for group in CFG['groups']:
        for name, (verdict, note) in group['commands'].items():
            known[name] = (group['name'], verdict, note)
    names = [syntax.split()[0] for syntax, _ in entries]
    new = [n for n in names if n not in known]
    gone = [n for n in known if n not in names]
    result = {n: known.get(n, (CFG['unclassified'], '?', '')) for n in names}
    n_classified = len(names) - len(new)
    return result, new, gone


def first_sentence(lines):
    """The manual's first sentence of a command, cut to max_what characters at a word."""
    what = ' '.join(lines)
    what = re.split(r'(?<=[a-z0-9)])\. ', what)[0]
    if len(what) > CFG['max_what']: what = what[:CFG['max_what'] - 3].rsplit(' ', 1)[0] + ' ...'
    return what


def cell(text):
    """Text safe in a Markdown table cell: | escaped."""
    return text.replace('|', '\\|')


def version():
    """The installed xschem's version, the first line of xschem --version (XSCHEM V3.4.8RC)."""
    out = subprocess.run(['xschem', '--version'], capture_output=True, text=True, timeout=30).stdout
    return out.splitlines()[0].strip() if out else 'unknown'


def write(entries, classes, now):
    """The document: the head, one table per group in the YAML's order (then the unclassified ones), the tail; returns the counts."""
    counts = collections.Counter(v for _, v, _ in classes.values())
    order = [g['name'] for g in CFG['groups']] + [CFG['unclassified']]
    rows = {g: [] for g in order}
    for syntax, lines in entries:
        group, verdict, note = classes[syntax.split()[0]]
        rows[group].append(setTmplt(T['row'], dict(syntax=cell(syntax), what=cell(first_sentence(lines)),
                                                   verdict=CFG['verdicts'][verdict], note=cell(note))))
    tables = []
    for group in order:
        if not rows[group]: continue
        head = setTmplt(T['table_head'], dict(k=len(tables) + 1, group=group, n=len(rows[group])))
        tables.append(head + '\n'.join(rows[group]) + '\n')
    shown = ', '.join(f'{CFG["verdicts"][v]} {counts[v]}' for v in CFG['verdicts'] if counts[v])
    fill = dict(n=len(entries), counts=shown, version=now, manual=CFG['manual'], date=time.strftime('%Y-%m-%d'))
    text = setTmplt(T['head'], fill) + '\n' + '\n'.join(tables) + setTmplt(T['tail'], fill)
    Path(CFG['doc']).write_text(text)
    return shown


def run(command):
    """The example: the manual read and classified, and one command's group and verdict; nothing written."""
    entries = extract(CFG['manual'])
    classes, new, gone = classify(entries)
    group, verdict, note = classes[command]
    return group, verdict


def main():
    """No option: write the document. --check: compare the installed version with classified_for. --example / --debug: the example."""
    ap = argparse.ArgumentParser(description="xschem's Tcl commands with our verdicts: docs/xschem_commands_doc.md")
    ap.add_argument('--check', action='store_true', help='only say whether xschem is the version the verdicts were made for (exit 1 if not)')
    ap.add_argument('--example', action='store_true', help="print the steps for the YAML's example command")
    ap.add_argument('--debug', action='store_true', help='then step through it in the debugger')
    ap.add_argument('--stops', default=','.join(CFG['example']['stops']), help='functions to stop in, separated by commas')
    a = ap.parse_args()
    now = version()
    if a.check:
        same = now == CFG['classified_for']
        print(setTmplt(T['version_ok'] if same else T['version_changed'], dict(version=now, classified=CFG['classified_for'])))
        sys.exit(0 if same else 1)
    if a.example or a.debug:
        command = CFG['example']['command']
        group, verdict = run(command)
        sbs.show_example(__file__, run, command, CFG, dict(manual=CFG['manual']), dict(command=command, group=group, verdict=verdict))
        if a.debug: sbs.debug(__file__, run, command, [s for s in a.stops.split(',') if s], T['debug_head'])
        return
    entries = extract(CFG['manual'])
    classes, new, gone = classify(entries)
    shown = write(entries, classes, now)
    print(setTmplt(T['written'], dict(doc=CFG['doc'], n=len(entries), counts=shown)))
    if new: print(setTmplt(T['new'], dict(names=', '.join(new))))
    if gone: print(setTmplt(T['gone'], dict(names=', '.join(gone))))
    if now != CFG['classified_for']: print(setTmplt(T['version_changed'], dict(version=now, classified=CFG['classified_for'])))


if __name__ == '__main__':
    main()
