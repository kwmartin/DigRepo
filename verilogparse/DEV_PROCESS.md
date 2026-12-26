# Development process: g22 and g23

Two machines are used: **g22** (work, the source of truth) and **g23** (home). One command keeps them
identical: `devsync`. This document is the only description of the process; the other documents
point here. When the process changes, `devsync.py`, `devsync.yaml` and this document change together.

Written 2026-11-07, after g23's std28_lib was found on a branch left open on 2026-11-06, so that g22's
new cells (TST_OSC_GF2 and others) never reached g23's files, and no tool reported it
(plan: `~/.claude/plans/g22-said-g23-was-composed-pelican.md`).

---

## 1. How to use it

**At the start and at the end of every session, on whichever machine you are on, type:**

```
devsync
```

It is the same command on g22 and g23, at the start and the end. It does everything itself and ends
with one of two lines:

- `MATCH: g22 and g23 are identical` — start (or stop) working.
- `DIFFERENT: g22 and g23 are not identical` — a message above it says what to do. Do it, then type
  `devsync` again.

`devsync --dry-run` says what it would do without changing anything.

`devsync --check` (about 3 s) only compares: it prints each machine's **state number** (16 hex digits,
the same on both machines exactly when they are identical) and `SAME` or `DIFFERENT`, naming the
repositories that differ. `devsync --id` prints this machine's number alone. Neither changes anything;
to make the machines match, run `devsync`.

The only times it needs you:

| Message | What to do |
|---|---|
| `g22 can't be reached` (or g23) | Check the VPN / ssh to that machine, then `devsync` again. Nothing was changed. |
| `close xschem on g23` (or g22) | Close xschem on that machine, then `devsync` again. |
| `the machines are on different branches` ... `Use which branch on both machines?` | Type 1 (g22's branch) or 2 (g23's branch). The work on the other branch stays on it. 3 stops. |
| `both machines have new commits ..., and merging them conflicts` | It shows the commits on each side and, for each conflicting file, the lines as on g23 (`-`) and on g22 (`+`). Change files on either machine if you want (commit or not), then press Enter. If they still conflict, type 1 (g23 overwrites g22), 2 (g22 overwrites g23) or 3 (abort: nothing more changes). On 1 or 2 the overwritten machine's commits are kept on a branch `diverged/<machine>/<date>` on both machines. |
| `Saved iterations ... resume NAME` | Only information: an iteration (an alternative schematic, `cnvrtViewDrw/lib/iterate.py`) that devsync closed. To go on with it: `cd /home/martin/IC_Design/Viewdraw/cnvrtViewDrw && vy lib/iterate.py resume NAME`. |
| `std28_lib has N edits on main, not in an iteration` ... `k = keep them in main ... s = save them as an iteration` | You edited std28_lib without `vy lib/iterate.py start`. Type **k** if the edits are corrections that belong in main: they are committed, and devsync then runs `vy lib/merge.py register` on g22 (the changed cells checked again, out/ takes their files, as `keep` does) and synchronizes once more. Type **s** if they are an experiment: give a name (Enter takes `edits_<date>`); they are saved as iteration `iter/<machine>/<name>` and std28_lib goes back to main; `vy lib/iterate.py resume <name>` continues them. Close xschem first for **s**. |
| `xschem: N new upstream commits ...: run xsup` | Only information: Stefan Schippers has pushed new xschem commits that this machine's clone (`/home/martin/IC_Design/Xschem/xschem`) doesn't have. When convenient, type `xsup` on that machine: it pulls, re-applies our patches, builds and installs (`xschem_patches/README.md`). `up to date` needs nothing. |
| `out/: N file(s) no converter tool wrote` ... `NOT synchronized: cnvrtViewDrw` | Files in `cnvrtViewDrw/out/` were saved by hand (e.g. from an xschem started with `cnvrt.xschemrc`), not written by the converter. Copy any you want to keep into std28_lib, then `cd /home/martin/IC_Design/Viewdraw/cnvrtViewDrw && vy lib/handsaved.py --move` (each goes to `~/leftovers-<date>/cnvrtViewDrw-out/`, nothing deleted), then `devsync` again. Nothing of cnvrtViewDrw was committed. |
| `SimLib: tools/check_models.py failed` (above it: `std28_bsimimg.osdi is MISSING` or `DIFFERS from the committed build`) | The compiled std28 transistor models (`/home/martin/IC_Design/Testbenches/NgSpice/osdi_libs/std28_bsimimg.osdi`, confidential, not in git) on that machine are not the build whose SHA-256 is committed in SimLib `tools/bake_models_installed.yaml`: every std28 SPICE run there would fail. On that machine: `cd /home/martin/IC_Design/Testbenches/NgSpice/SimLib && vy tools/bake_models.py`, then `devsync` again. Nothing was changed. |
| `TwosCmplt_Rust: tools/build_tools.py failed` (above it: `Rust tools out of date`, or cargo's error) | The Rust programs (`vcd_count` for *Count Power*, `vcd_filter` for the Waveform Viewer, `tp_rust` for *Arch Sim + Timing* with the Rust engine, `archsim_gen` and `archsim_run` for the Rust functional simulator) are older than their source on that machine. After `devsync --check` or `--dry-run`: type `devsync`, which builds them. After `devsync` itself: the build failed; tell Claude. |
| `STOP: tell Claude` | Something devsync doesn't handle; nothing more was changed. |

**To put the work on GitHub in DigRepo too, type one command instead of `devsync`**, on either machine (2026-12-26):

```
cd /home/Dropbox/IC_Design/DigRepo && vy tools/publish.py
```

It runs `devsync`, copies what changed into DigRepo and publishes it on g22 without tests, and runs `devsync` again so that both machines have
DigRepo's new commit (DigRepo `docs/publish.md`). The tests run every night at 03:11 on g22; `vy tools/nightly.py --status` says how they ended.
Claude finishes and commits all its work before asking for this, so that it is needed only once.

**During a session** you work as before: commit when you like (or not; devsync commits what is left),
start and reset iterations with `vy lib/iterate.py` in cnvrtViewDrw (starting one is optional: std28_lib
edits made on main are asked about at the end, see the table), keep an iteration on g22 with
`vy lib/iterate.py keep NAME`. Don't push to GitHub yourself: devsync does it from g22.

---

## 2. Reference: exactly what devsync does

### 2.1 Files and settings

| What | Where |
|---|---|
| the program | `/home/martin/.xschem/verilogParse/devsync.py` (run with `vy`) |
| repositories, messages, options | `/home/martin/.xschem/verilogParse/devsync.yaml` |
| the command `devsync` | `~/bin/devsync` on g22 and g23: a two-line script, `exec <vy's python3> /home/martin/.xschem/verilogParse/devsync.py "$@"` (not a link: the system python3 has no `yaml`) |
| the other machine | `ssh g22` from g23, `ssh g23` from g22 (keys, no password); one shared ssh connection per run (`ControlMaster`, socket `/tmp/devsync-<hash>`, kept 60 s) |

Repositories (`devsync.yaml` `repos`, in this order, a submodule before its parent):

| Name | Path (the same on both machines) | Branch kept identical |
|---|---|---|
| std28_lib | `/home/martin/.xschem/verilogParse/lib/std28_lib` (submodule of verilogParse) | always `main`; iterations (`iter/*`) are closed first |
| verilogParse | `/home/martin/.xschem/verilogParse` | the branch g22 is on |
| SimLib | `/home/martin/IC_Design/Testbenches/NgSpice/SimLib` (postcheck `tools/check_models.py`, §2.4) | the branch g22 is on |
| cnvrtViewDrw | `/home/martin/IC_Design/Viewdraw/cnvrtViewDrw` | the branch g22 is on |
| TwosCmplt | `/home/Dropbox/programming/Swift/TwosCmplt` | the branch g22 is on |
| .claude | `/home/martin/.claude` (Claude's `CLAUDE.md`, settings, skills, plans, each project's `memory/`; its `.gitignore` leaves out transcripts, caches and runtime state) | the branch g22 is on |
| esp | `/home/martin/esp` (ESP-IDF projects for the XIAO ESP32-C6 and Waveshare ESP32-P4 boards; the toolchains in `~/.espressif` are not synced, each machine installs them from `env/eim_config_*.toml`) | the branch g22 is on |
| CarrySave | `/home/Dropbox/programming/Python/CarrySave` (bit-accurate fixed-point multiplier models and their cost evaluation, Python; added 2026-11-26) | the branch g22 is on |
| cmddb | `/home/martin/cmddb` (a DuckDB database of useful command-line tools and the `cmdinfo` lookup command; the database and venv are git-ignored, so run `~/cmddb/rebuild.sh` on a machine after its scripts change; added 2026-12-02) | the branch g22 is on |
| DigRepo | `/home/Dropbox/IC_Design/DigRepo` (the public tool repository: copies from the other repositories, made only by its `sync/sync.py`; plan `~/.claude/plans/we-will-start-to-pure-wadler-of-01dd1241-2b47-4291-904a-86faac5fd42c.md`; added 2026-12-03, `github: false` until it has a GitHub repository) | the branch g22 is on |
| TwosCmpltLib | `/home/Dropbox/programming/julia/TwosCmpltLib` (fast Julia two's-complement fixed-point library; public GitHub repository kwmartin/TwosCmpltLib; added 2026-12-09, row added 2026-12-11 — it was missing from this table) | the branch g22 is on |
| TwosCmplt_Rust | `/home/Dropbox/programming/Rust/TwosCmplt_Lib` (Rust two's-complement fixed-point library, the fourth of the compatible family; public GitHub repository kwmartin/TwosCmplt_Rust; added 2026-12-11; postcheck `tools/build_tools.py`, §2.4) | the branch g22 is on |

`local_only` (never committed, never compared): `.serena`, `.codegraph`, `.claude/settings.local.json`.
Everything a repository's `.gitignore` ignores is also left alone.

**"Identical"** means, for every repository: the same branch checked out on both machines, the same
commit (HEAD), no uncommitted change (tracked or new, `local_only` and ignored files apart), and for
verilogParse, std28_lib's checked-out commit equal to the commit verilogParse records for it.

Notation below: **M** is the machine a command runs on, **O** the other machine, **P** the repository's
path, **B** the branch kept identical, **O:P** the other machine's repository as an ssh address
(e.g. `g23:/home/martin/IC_Design/Testbenches/NgSpice/SimLib`). A command on the machine devsync wasn't
started on runs there as `ssh <machine> 'cd P && git ...'`, with its standard input closed (so ssh
can never swallow an answer you type to devsync).

### 2.2 Step 1: reach the other machine

`ssh -o BatchMode=yes -o ConnectTimeout=10 O true`. If it fails: message `can't be reached`, exit
status 1, nothing changed.

### 2.3 For each repository, in the order above

**a. Checks.** On each machine: `git rev-parse --git-dir` (fails: not a repository, STOP) and
`git branch --show-current` (empty: detached HEAD, STOP, with the `git switch` to type).

**b. Close an open iteration** (std28_lib only). On each machine where `git branch --show-current`
starts with `iter/`:
1. `pgrep -x xschem` on that machine; if xschem runs: STOP (an open schematic would be saved back
   over the restored file).
2. `vy /home/martin/IC_Design/Viewdraw/cnvrtViewDrw/lib/iterate.py reset` on that machine. That
   (see `cnvrtViewDrw/lib/iterate.py`, function `reset`):
   - `git add -A` and `git commit` on the iteration's branch: the iteration's uncommitted files are
     saved in a commit `iteration NAME (machine): snapshot DATE`;
   - saves the Verilog netlists the iteration changed in `verilogParse/ver_lib` into the
     iteration's store (`<std28_lib git dir>/iterate/<branch>/`) and puts `ver_lib/` back as committed;
   - `git switch -q main`: the folder's files become main's;
   - runs `vy lib/merge.py verify` (it may wait up to 60 s per repository for the other machine;
     its result is not used here).
3. If the branch is still `iter/...`: STOP, with iterate.py's output.

**b2. Edits on main** (std28_lib only; plan `~/.claude/plans/devsync-edits-on-main.md`). On each machine
where std28_lib is on main with uncommitted files (`local_only` left out), devsync lists them and asks
**k** or **s** (`--dry-run`: says it would ask):
- **k**: nothing now; step **e** commits them on main. After all repositories are synchronized,
  `vy lib/merge.py register` runs on g22 (in cnvrtViewDrw: the changed cells checked again, the pages in
  `std28_lib/merge/` rewritten, out/ takes their files and is committed), then every repository is
  synchronized a second time (without this question) so both machines get register's results.
- **s**: asks a name (letters, digits, `_ . -`; Enter: `edits_<YYYY-MM-DD_HHMM>`); `pgrep -x xschem`
  (running: STOP); `iterate.py start NAME --carry-ver` (the edits and `ver_lib`'s uncommitted netlists go
  into the new iteration) and `iterate.py reset` (as in **b**). If std28_lib is not back on main and clean:
  STOP, with iterate.py's output.

**b3. The repository's own check** (`precheck` in devsync.yaml; cnvrtViewDrw only, designer, 2026-11-17).
On each machine, `vy <repo>/<precheck>` (cnvrtViewDrw: `lib/handsaved.py`, which lists the `.sch`/`.sym`
files in `out/` that no converter tool wrote: changed and uncommitted, new, or not a converter file name).
If it exits non-zero: its output is shown and this repository STOPs before step **e**, so nothing
hand-saved is committed into out/. A machine that doesn't have the script yet skips it (it arrives
with the sync). Skipped in tests (`DEVSYNC_TEST`).

**c. The branch B.** std28_lib: `main`. The others: if `git branch --show-current` is the same on
both machines, that branch; if not, devsync asks (1 = g22's, 2 = g23's, 3 = stop). On the machine
that must change branch: step **e** first (its work is committed on the branch it leaves), then, if it
has no branch B, `git fetch -q --no-tags O:P B:B` (creates B as a copy of O's B), then
`git switch -q B`.

**d. Catch up** (first on g22, then on g23). On M:
- `git fetch -q --no-tags O:P '+refs/heads/*:refs/remotes/O/*'` — copies every branch of O into M's
  *remote-tracking* refs `refs/remotes/O/...` (e.g. `g23/main`). It changes no branch and no file of M;
  `+` lets these records be replaced when O's branch was rewound.
  A fetch is skipped when nothing has moved a branch of this repository, on either machine, since M's
  last fetch in this run (devsync counts its own commits, merges, resets, switches and branch copies).
- If M's B is an ancestor of `refs/remotes/O/B` (`git merge-base --is-ancestor`): `git merge -q
  --ff-only refs/remotes/O/B` — moves B forward to O's commit and updates the files. Git refuses
  (and devsync carries on) if an uncommitted change of M's is in a file the merge would change; then
  step **e** commits it and step **f** merges.

**e. Commit what is uncommitted** (g22, then g23). On M:
`git status --porcelain --untracked-files=all -- . ':(exclude).serena' ...` lists the changes; if any:
- `git add -A -- . ':(exclude).serena' ...` — stages every change, new and deleted files included;
- `git -c core.hooksPath=/dev/null commit -q -m "devsync M DATE: FILES"` — the post-commit hook is
  switched off for this commit, because devsync moves the commit itself.

For verilogParse, a std28_lib at another commit than recorded shows as `lib/std28_lib` here, and the
commit records std28_lib's new commit.

**f. Transfer** (history moves only by fetching; nobody pushes into the other machine).
On g22:
1. `git fetch -q --no-tags g23:P '+refs/heads/*:refs/remotes/g23/*'` (as in **d**).
2. If g22's B equals `g23/B`: nothing. If g22's B is an ancestor: `git merge -q --ff-only
   refs/remotes/g23/B`. If `g23/B` is an ancestor of g22's B: nothing (g23 catches up in 3–4).
3. Otherwise both have new commits (*diverged*):
   `git -c core.hooksPath=/dev/null merge -q --no-ff --no-edit -m "devsync: merge g23's commits into B"
   refs/remotes/g23/B`. If git merges with no conflict, done (g23 fast-forwards to the merge in 4).
   If it conflicts:
   - `git diff --name-only --diff-filter=U` lists the conflicting files; `git merge --abort` puts g22
     back exactly as before the merge;
   - shows `git log base..B` for each side (base = `git merge-base B refs/remotes/g23/B`) and, per
     conflicting file, `git diff refs/remotes/g23/B B -- FILE` (`-` lines as on g23, `+` as on g22);
   - waits for Enter; then step **e** on both machines, step 1 again, and: if the two are now equal
     or one is an ancestor of the other, fast-forward (or nothing); otherwise the merge is tried once
     more;
   - if it still conflicts: asks 1 (g23 overwrites g22), 2 (g22 overwrites g23), 3 (abort, STOP).
     On 1 or 2, with L the overwritten machine and W the other, S = `diverged/L/DATE`:
     on L `git branch -f S B` (L's commits kept on S); on W `git fetch -q --no-tags L:P '+S:refs/heads/S'`
     (the same branch on W); on L `git fetch` as in **d**, then `git reset -q --keep refs/remotes/W/B` —
     L's B becomes W's commit and the files follow; `--keep` refuses if an uncommitted change would be
     lost (there is none after step **e**).

On g23:

4. `git fetch -q --no-tags g22:P '+refs/heads/*:refs/remotes/g22/*'`; if g23's B is an ancestor of
   `g22/B`: `git merge -q --ff-only refs/remotes/g22/B`.

On both:

5. **Iteration and diverged branches**: `git fetch -q --no-tags O:P 'refs/heads/iter/*:refs/heads/iter/*'
   'refs/heads/diverged/*:refs/heads/diverged/*'` — copies O's `iter/...` and `diverged/...` branches
   as M's own branches. Skipped when M already has every one of O's (compared locally:
   `git for-each-ref refs/remotes/O/iter refs/remotes/O/diverged` against `refs/heads/iter`,
   `refs/heads/diverged`). Without `+`, only new branches and fast-forwards are taken; a branch that
   differs on the two machines is not changed and is listed (`not copied`). So an iteration made on
   one machine can be resumed or kept on the other.

**A STOP in one repository** leaves that repository NOT synchronized and devsync goes on with the next
(verilogParse is skipped when std28_lib stopped, so it never records an unsynchronized std28_lib).

### 2.4 The result

For each repository and machine: `git branch --show-current`, `git rev-parse HEAD`, step **e**'s
status list (empty = clean) and, for verilogParse, `git ls-tree HEAD lib/std28_lib` against
std28_lib's `git rev-parse HEAD`. Printed as a table, one line per repository and machine, `MATCH` or
`DIFFERENT`.

If every repository matches (and it isn't a dry run):
- **GitHub** (decision C, designer 2026-11-07): on g22, for each repository, `git push --porcelain
  origin B` (never from g23, never `--force`: if GitHub has commits g22 doesn't, the push is refused
  and reported). A repository marked `github: false` in devsync.yaml (no GitHub repository yet, e.g.
  DigRepo) is not pushed: `not pushed (github: false)`. Skipped ("already up to date") when g22's record of GitHub, `refs/remotes/origin/B`
  (updated by every successful push), is already B's commit. On g23, `git fetch -q --no-tags origin`,
  so g23's record of GitHub (`origin/B`) is up to date and `git status` doesn't report "ahead of
  origin" by mistake; skipped when that record is already B's commit.
- **cnvrtViewDrw's check**: `vy /home/martin/IC_Design/Viewdraw/cnvrtViewDrw/lib/merge.py verify`
  (out/ and std28_lib agree on both machines). Its failure, or a "not checked" in its output, makes
  the result DIFFERENT. Its result depends only on the commits of cnvrtViewDrw and std28_lib, so after
  a success that pair is written to `<verilogParse git folder>/devsync-verified` (not part of the
  repository), and verify isn't run again while both are unchanged ("passed already at these
  commits").

Then the **postcheck** of each repository that has one (`postcheck` in devsync.yaml; designer, 2026-12-08),
also in a dry run and in `devsync --check`: on each machine, `vy <repo>/<postcheck>` in the repository.
A non-zero exit shows its output and makes the result DIFFERENT (`--check`: DIFFERENT); it changes no repository,
and the GitHub push above has already happened, since the repositories themselves match. A machine without
the script yet skips it (`not there yet`). It runs after the sync, not before like **b3**'s precheck, so a
machine checks against what it has just received. SimLib's is `tools/check_models.py`: the compiled std28
models, `osdi_libs/std28_bsimimg.osdi` (confidential, outside git, built by `tools/bake_models.py` on each
machine), must exist and have the SHA-256 committed in `tools/bake_models_installed.yaml`, which
`bake_models.py` writes; so a model change baked on one machine reaches the other as a changed checksum,
and devsync says what to run there. (Added after g22 ran from 2026-12-02 to 2026-12-08 without the library
that SimLib f383003a, synced from g23, required: 99 of 101 nightly SPICE steps failed each night, unseen.)
SimLib's `nightly_calibration.py` runs the same check first and runs nothing if it fails.

TwosCmplt_Rust's postcheck is `tools/build_tools.py` (designer, 2026-12-22): on each machine it runs
`cargo build --release --offline` for `vcd_count`, `vcd_filter`, `tp_rust`, `archsim_gen` and `archsim_run` (`TOOLS` in
the script), which builds a program only when its source is
newer (`target/` is ignored by git, so the built programs are never synced). In `devsync --check` and `--dry-run`
devsync adds the arguments of `postcheck_look` (`--look`): the script then only says what is out of date and builds
nothing. (Added after `vcd_count`, synced to g23 on 2026-12-17, was found never built there on 2026-12-22, so that
Count Power could not run. The last three were added the same day: `tp_rust` on g23 was older than its option
`--changes`, which stopped Arch Sim + Timing with the Rust engine.)

Then the saved iterations (`git for-each-ref refs/heads/iter` in std28_lib), then **xschem**
(designer, 2026-11-15): on each machine, `xschem_check` from devsync.yaml
(`xschem_patches/check_xschem_updates.sh`: `git fetch` in the xschem clone, then the number of upstream
commits not in it; `--no-fetch` in a dry run). One line per machine, information only: it never
changes the result, and a machine where the check can't run says `not checked`. The same script runs
daily from a systemd user timer with a desktop notification (`xschem_patches/README.md`). Then `MATCH`
or `DIFFERENT`. Exit status 0 for MATCH, 1 otherwise.

### 2.5 The state number (`devsync --id`, `--check`; designer, 2026-11-07)

One 64-bit number per machine, which changes when anything in any repository changes.

**Per repository**, on machine M: SHA-256 over these text lines, joined by newlines, and its first 16 hex
digits are the repository's identifier:
1. the repository's name (`devsync.yaml`), so two repositories can never cancel each other below;
2. `git branch --show-current`;
3. `git rev-parse HEAD`. A commit is git's own hash of every committed file (and of the history), so this
   line covers all committed content. For verilogParse it includes the commit it records for std28_lib;
4. for each entry of `git status --porcelain -z --untracked-files=all -- . ':(exclude).serena' ...`
   (sorted by path; `local_only` and ignored files left out): `XY path hash`, with the hash from
   `git hash-object -- path` (the file's *content*, so a timestamp-only touch changes nothing), or `deleted`,
   or `submodule` for verilogParse's `lib/std28_lib` entry (std28_lib has its own identifier);
5. `git for-each-ref --format='%(refname) %(objectname)' refs/heads/iter refs/heads/diverged`: the
   saved iterations and diverged branches.

**The machine's state number** is the exclusive OR of the repositories' identifiers (one per repository of `devsync.yaml`, ten since 2026-12-03), as 16 hex digits.
The same number on g22 and g23 means the same branch, commit, uncommitted contents and saved branches
in every repository; the chance that two different states give the same number is about 1 in
1.8·10^19. `devsync --check` computes both machines' numbers from this machine (the other's over ssh),
so both are computed by the same code. Every `devsync` run ends with both numbers.

Measured 2026-11-07: `--id` 0.16 s, `--check` 2.8 s (the 15 s limit set by the designer).

### 2.6 What else moves commits between the machines

- **post-commit hooks** (`~/bin/git-post-commit-sync`, installed as `.git/hooks/post-commit` in
  verilogParse, std28_lib and cnvrtViewDrw): after each commit you make, `git push <home|work> <branch>`
  in the background. On g22 the `home` remote is g23; the receiving repository has
  `receive.denyCurrentBranch updateInstead`, so the push also updates g23's files **only if** that
  branch is checked out there and has no uncommitted changes, and is refused otherwise. On g23 the
  remote is `work` (= g22; until 2026-11-07 g23 had a `home` remote naming g23 itself, copied from
  g22 by the old rsync, so g23's hook did nothing). devsync doesn't rely on the hooks: they only
  bring commits earlier. Nothing is ever pushed to GitHub from g23.
- **push-to-checkout hooks** (`~/bin/git-push-to-checkout`, installed as the `push-to-checkout` hook
  of std28_lib and verilogParse on g22 and g23; 2026-11-12): on the receiving machine they update
  the files to the pushed commit, and refuse the push (nothing changed) when there are uncommitted
  or staged changes. std28_lib is a submodule: git runs its hook inside its git directory
  (`verilogParse/.git/modules/lib/std28_lib`) and takes that for the work tree, so the hook finds
  the real one from `core.worktree`. The old hook (`git read-tree --reset -u HEAD "$1"`, from
  2026-08) wrote std28_lib's files into that git directory instead (the files stayed old and
  looked like uncommitted changes that would undo the commit; 2,318 stray copies moved to
  `~/leftovers-2026-11-12/std28_lib-gitdir-<machine>/`) and, in verilogParse, discarded
  uncommitted edits. git's own `updateInstead` without a hook refuses every push into the
  submodule (it takes the git directory for the work tree too).
- **`iterate.py keep NAME`** on g22 fetches an iteration made on g23 (`git fetch home ...`).
- Retired 2026-11-07 (in `~/leftovers-2026-11-07/`): `sync-work-to-home` and
  `auto-sync-work-to-home` (rsync of whole trees g22 → g23, `.git` included), `git-home-sync.sh` and
  `git-start.sh` (verilogParse only). Never sync a git repository with rsync, and never use rsync
  `--delete*` (`~/.claude/CLAUDE.md`).

### 2.7 Testing a change to devsync

`DEVSYNC_TEST=<folder>` makes devsync work on copies `<folder>/g22/<path>` and `<folder>/g23/<path>`
with no ssh, and `DEVSYNC_MACHINE=g22|g23` says which machine it pretends to run on (a file
`<folder>/<machine>/xschem.running` stands for xschem running there). The cases replayed before the
first use (2026-11-07; `bash devsync_test/cases.sh <scratch folder outside any repository>`, PASS/FAIL per case), each ending at MATCH or at the stated message with no commit lost: identical;
one machine behind or ahead; uncommitted files; an open iteration with an uncommitted edit while the
other machine adds cells (the 2026-11-06 incident); xschem running; diverged with no conflict;
identical uncommitted edits on both; a conflict resolved each way, aborted, and fixed by the designer
while devsync waits; different branches, each way; `.serena`; std28_lib moved but not recorded; dry
run; a second run doing nothing; a run from g22; std28_lib edits on main kept (k), saved as an iteration
(s), saved with `ver_lib` netlists under the default name, and a dry run with such edits (added
2026-11-07; `register` itself is skipped in the tests); the postcheck (added 2026-12-08, cases 20a, 20b: a stand-in
`tools/check_models.py` committed in the synthetic SimLib passes where `NgSpice/models.ok` exists: on both,
MATCH; missing on g22, DIFFERENT with its message, from the run and from `--check`; added 2026-12-22, case 20c: a stand-in
`tools/build_tools.py` gets no argument in a run and `--look` in `--check` and `--dry-run`). After each, the two state numbers must be equal exactly
when the run printed MATCH. Then single changes on g23, each of which must change the state number (edit
one byte, new file, deleted file, commit, branch switch, new iteration branch, std28_lib moved, an edit in
`.claude`) or must not (a `.serena` file, a timestamp-only touch).
The synthetic repositories (`devsync_test/mk.sh`, `cases.sh` `ALL`) must be every repository of
devsync.yaml: esp was missing from them until 2026-11-15, and every case stopped at "not a git repository".
The xschem check is skipped in the tests.

Run time (2026-11-07, g23, nothing to do): about 15 s, mostly the five fetches each way between the
machines. The first real run took 69 s, because `iterate.py reset` waits in its own `verify`.
