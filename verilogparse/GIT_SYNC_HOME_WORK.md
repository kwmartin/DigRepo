# Home ↔ Work Git Synchronisation

> **Replaced 2026-11-07 by `devsync`: see [DEV_PROCESS.md](DEV_PROCESS.md).** Run `devsync` at the
> start and end of every session, on either machine. The scripts below (`git-home-sync.sh`,
> `git-start.sh`, the rsync of working trees) are retired; this file is kept as history.

Two machines develop this project: **home** (`g23`) and **work** (`g22`,
reachable from home over openvpn; home is reachable from work as `g23`).
All pushes to GitHub (`origin`) are made **from work only**. At home you still
commit freely; commits are mirrored to work automatically, and a single script
sends everything onward to GitHub.

```
 home (g23) ──git push──▶ work (g22) ──git push──▶ origin (github)
     │                        ▲
     └── rsync (uncommitted ──┘
         tree files, .git excluded)
```

## The one rule

**Commit before you switch machines.** History (commits) travels via `git
push`; uncommitted files travel via rsync. Nothing on earth can merge two
machines' *uncommitted* edits, so end every session on either machine with
your work committed (or deliberately left dirty on that one machine only).

## Components

| Piece | Location | Purpose |
|---|---|---|
| `git-start.sh` | `~/bin/` (also committed at repo root) | run first thing each session: fetch origin, show ahead/behind |
| `git-home-sync.sh` | `~/bin/` (also committed at repo root) | home → work sync + push to origin from work |
| `git-post-commit-sync` | `~/bin/` (also committed at repo root), installed as `.git/hooks/post-commit` | pushes each commit to the mirror remote in the background |
| remote `work` | home repos | `g22:/home/martin/.xschem/verilogParse` |
| remote `home` | work repos | `g23:/home/martin/.xschem/verilogParse` |
| `receive.denyCurrentBranch updateInstead` | all 4 repos (2 per machine) | lets a push also update the receiving machine's checked-out tree; refuses instead of overwriting uncommitted work |
| `ssh2` | `~/bin/` (also committed at repo root) | rsync of working-tree files to the other machine; `.git/` is excluded by design |
| `~/.exclude_files` | home directory root (**not** `~/bin/`), also committed at repo root | exclude list used by `ssh2` and `git-home-sync.sh` |

All the scripts above are also tracked in this repository (commit 83f4230,
pushed to origin), so a wipe of `~/bin` on either machine is recoverable with
`git show`. `git-home-sync.sh` was lost when g23's home directory was wiped on
2026-10-05 and had to be rebuilt from this document; that is why they are now
committed here.

`git-sync.sh` (auto-commit + push) should **no longer be used at home** — its
auto-snapshot commits were the source of the divergence problems. It may also
be retired at work in favour of normal commits + `git push`.

## One-time setup

Already done on the home machine (2026-08-01):

- [x] `git config receive.denyCurrentBranch updateInstead` (parent + submodule)
- [x] `git remote add work g22:/home/martin/.xschem/verilogParse` (parent)
- [x] submodule remote `work` = `g22:/home/martin/.xschem/verilogParse/lib/std28_lib`
      (**not** the parent path — first attempt got this wrong)
- [x] hooks installed: `.git/hooks/post-commit` and
      `.git/modules/lib/std28_lib/hooks/post-commit`
      (the submodule's real git dir lives under the parent's `.git/modules/`)

Still to do **on g22** (ssh in, then in `~/.xschem/verilogParse`):

```bash
# 1. verify the receiving-end setting is really there (both repos)
git config receive.denyCurrentBranch           # must print: updateInstead
git -C lib/std28_lib config receive.denyCurrentBranch

# 2. add the mirror back to home (allows work → home pushes, incl. hook)
git remote add home g23:/home/martin/.xschem/verilogParse
git -C lib/std28_lib remote add home g23:/home/martin/.xschem/verilogParse/lib/std28_lib

# 3. optional cleanup: the 'work' remote on g22 points at g22 itself — harmless
git remote remove work; git -C lib/std28_lib remote remove work

# 4. install the auto-sync hook in both repos on g22 (run from g23)
scp ~/bin/git-post-commit-sync g22:bin/git-post-commit-sync
ssh g22 'cd ~/.xschem/verilogParse && \
  install -m 755 ~/bin/git-post-commit-sync "$(git rev-parse --git-dir)/hooks/post-commit" && \
  install -m 755 ~/bin/git-post-commit-sync "$(git -C lib/std28_lib rev-parse --git-dir)/hooks/post-commit"'
```

The `git rev-parse --git-dir` form avoids assuming where the submodule's real
git dir lives (it is typically `.git/modules/lib/std28_lib` inside the
parent's `.git`, but this works regardless).

For any *other* repo you want in this scheme, repeat: remotes both ways,
`updateInstead` on both sides, hook in both — either by scp+install as above,
or (on the machine itself) `install -m 755 ~/bin/git-post-commit-sync
"$(git rev-parse --git-dir)/hooks/post-commit"` from inside the repo
(submodule-aware if applicable).

## Daily workflow — at home

1. **Start of session:** `~/bin/git-start.sh` in the project. If it reports
   commits on origin you don't have (work pushed yesterday), merge/pull first.
2. **Work and commit as normal.** After every commit, the post-commit hook
   silently pushes to g22 in the background. If g22 is unreachable, nothing
   breaks — the next successful push fast-forwards it.
3. **Before switching to work, or when you want it on GitHub:**

   ```bash
   ~/bin/git-home-sync.sh
   ```

   This pushes submodule + parent history to g22, rsyncs the uncommitted
   working tree (reports, generated files), then ssh's to g22 and pushes both
   repos to origin.
4. At work, the tree already matches home. Just continue.

## Daily workflow — at work

1. Start of session: `~/bin/git-start.sh`; if it shows new commits from home
   (they arrive via `git-home-sync.sh`, which already updated g22's tree), or
   via origin — merge as needed.
2. Commit as normal; the hook mirrors each commit to home (`g23`) when
   reachable.
3. Push to GitHub whenever you like: `git push` (and `git -C lib/std28_lib
   push` when the submodule changed). This is the only machine that talks to
   origin.
4. Uncommitted tree files return to home by rsync from work if you need them
   there before your next home session:

   ```bash
   ~/bin/ssh2 g23
   ```

## Troubleshooting

| Symptom | Meaning / fix |
|---|---|
| hook "did nothing" | it is silent by design. Check with `git push work main --dry-run` — if it says "Everything up-to-date", the hook worked. |
| `git-home-sync.sh` fails: **non-fast-forward** | the work machine has commits home lacks. On g22: `git fetch origin` / merge, or pull them home via `git pull`; then re-run. |
| fails: **refusing to update checked out branch** | a file your new commit touches has uncommitted changes on g22. On g22: `git checkout -- <file>` (the rsynced copy is already in your commit) or commit it; re-run. |
| submodule skipped: detached HEAD | `git -C lib/std28_lib checkout main` before committing there. |
| trees drift (stray files linger on the other machine) | `rsync -u` never deletes and skips newer-at-destination files; occasional manual cleanup. Do **not** "fix" this by adding `--delete`/`--delete-excluded` — see the warning below. |

> **WARNING — never use `--delete` or `--delete-excluded` with
> `~/.exclude_files`.** The exclude file suppresses `.git/` and every dotfile
> (`- .*`), so `--delete-excluded` *deletes them on the receiving machine*.
> On 2026-08-01 this wiped g22's entire `.git` (parent + submodule),
> `.claude`, `.codegraph`, and `.venv`; recovery was possible only because
> home retained all history. `~/bin/ssh2` and `git-home-sync.sh` both carry
> this rule in comments now.

## What NOT to do

- Don't run `git-sync.sh` at home (auto-commits the working tree → the
  divergence messes of old).
- Don't `git push origin main` at home — origin is work's job, so there is
  exactly one pusher and divergence can't arise from the remote.
- Don't rsync `.git/` — history moves exclusively through `git push`, which
  refuses unsafe overwrites instead of silently clobbering refs.
