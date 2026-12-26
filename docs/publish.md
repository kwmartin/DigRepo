# publish.py: today's work on GitHub, in one command

`tools/publish.py` puts what is committed in the source repositories on GitHub, without tests: the nightly run (`docs/nightly.md`) does the
tests. The words source repository, snapshot and clone are explained in `docs/Test_DigRepo.md`.

## How to use it

On g22 or g23, from DigRepo's top folder, in a terminal:

```sh
vy tools/publish.py
```

It ends with one line: `DONE`, `STOPPED` or `FAILED`, with the reason. It takes the place of `devsync` followed by
`sync/sync.py` and `nightly.py --quick`.

| Command | What it does |
|---|---|
| `vy tools/publish.py` | all steps below |
| `vy tools/publish.py --copy` | without step 1, when `devsync` has just ended with MATCH |

It asks only two kinds of questions: those of `devsync` (such as what to do with edits that are not committed in std28_lib), and whether cells
that DigRepo does not have yet may become public.

**A test bench that DigRepo does not have yet** must first be marked Include in the dependency window (`vy sync/sync.py`, `docs/Help.md`),
followed by **Update**, which saves the mark and copies the cells. After that `publish.py` keeps it up to date by itself. Its question
about new cells comes when a test bench that is already included has begun to use another cell.

## What it does

| Step | What happens |
|---|---|
| 1 | `devsync`: g22 and g23 become identical. It commits what is not committed. If it does not end with MATCH, nothing is published |
| 2 | on g22, `tools/nightly.py --quick --update`: copies what changed in the source repositories, with the checks of `sync/sync.py`, looks for secrets, and puts the new snapshot on GitHub |
| 3 | if new cells were left out: names them and asks. After `y`, step 2 again with those cells |
| 4 | `devsync` again, if DigRepo has a new commit, so that the other machine gets it |

The snapshot is noted as untested, so the next night tests it, even if nothing else has changed.

## What every subroutine does

| Subroutine | What it does |
|---|---|
| `on_publisher` | runs a command in DigRepo's folder on g22: directly there, over ssh from g23 |
| `digrepo_commit` | the commit of DigRepo's `main` on g22; empty if g22 cannot be reached |
| `copy_and_publish` | step 2. Exit status 0: done; 3: done, but new cells were left out; anything else: failed |
| `devsync` | steps 1 and 4; whether it ended with MATCH |
| `yes` | asks the question of step 3. Without a terminal the answer is no |
| `publish` | the steps in order; returns the name of the closing text in `tools/publish.yaml` |
| `main` | reads the options, runs `publish`, prints the closing line with the time taken |

There is no line-by-line part and no worked example with numbers: the program only starts other programs.
`tests/test_publish.py` checks the order of the steps and every way it can end, with stand-ins for `devsync` and g22.
