#!/bin/sh
# DigRepo setup (resume-plan step 7). Idempotent; run from anywhere inside the repo:
#     sh setup.sh
# Creates the top-level venv, installs the pinned requirements, writes the xschem config from
# xschem/xschemrc.tmpl, and installs the mirror-guard commit hook.
set -e
TOP=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
cd "$TOP"

# 1. Virtual environment at the top level (git-ignored via .venv/, never committed).
[ -x .venv/bin/python ] || python3 -m venv .venv

# 2. Pinned dependencies (requirements.txt).
.venv/bin/pip install --quiet --upgrade pip
.venv/bin/pip install --quiet -r requirements.txt

# 3. xschem config: fill the template's @ROOT@ with this folder -> xschem/xschemrc.
#    sed rather than Python string.Template: this is a shell setup script, and @ROOT@ avoids
#    clashing with the ${XSCHEM_SHAREDIR} placeholder that xschem itself resolves at run time.
mkdir -p xschem
sed "s|@ROOT@|$TOP|g" xschem/xschemrc.tmpl > xschem/xschemrc

# 4. Mirror-guard commit hook (refuses hand commits touching sync-managed folders).
sh tools/install_hooks.sh

echo "DigRepo ready. Activate the venv with:  . .venv/bin/activate"