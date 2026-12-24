# nightly.py: a new DigRepo snapshot on GitHub every night

`tools/nightly.py` updates DigRepo from the source repositories, tests the result, and puts it on GitHub, every night at 03:11 on g22,
without asking anything. The words source repository, snapshot and clone are explained in `docs/Test_DigRepo.md`.

Contents: [How to use it](#how-to-use-it) · [1. What it does, in short](#1-what-it-does-in-short) ·
[2. When it does not publish](#2-when-it-does-not-publish) · [3. Files and settings](#3-files-and-settings) ·
[4. What every subroutine does](#4-what-every-subroutine-does) · [5. Checks of the program itself](#5-checks-of-the-program-itself)

## How to use it

Once, on g22, from DigRepo's top folder:

```sh
sh tools/install_nightly.sh              # starts the timer; the first run is at the next 03:11
sh tools/install_nightly.sh --remove     # stops it
```

| Command | What it does |
|---|---|
| `vy tools/nightly.py --quick` | on g22: puts DigRepo's last commit on GitHub now, without updating from the source repositories and without tests ([below](#publishing-quickly)) |
| `vy tools/nightly.py --status` | how the last run ended. Also from g23, which asks g22 |
| `vy tools/nightly.py --try` | everything except publishing: GitHub and DigRepo stay as they are |
| `systemctl --user start digrepo-nightly` | on g22: does the whole job now, and publishes |
| `journalctl --user -u digrepo-nightly` | on g22: what the runs printed |

If a run fails, or cells wait for your approval, a message stays on g22's screen until you click it. A good night shows nothing.

**Work of g23 reaches GitHub only after `devsync`,** because the program reads the repositories of g22. It makes a commit in g22's DigRepo when
something changed, so run `devsync` before you press Update in the dependency window on g23.

### Publishing quickly

`--quick` is for a change that needs no test, such as a sentence in the README. It does steps 1, 3, 4 and 6 of section 1:
a new clone, the snapshot, the check for secrets, and the push.

- Only what is committed on g22 is published. After work on g23, run `devsync` first. Changed files that are not committed are named in the output.
- It does not update from the source repositories, because an update without tests could publish something broken.
- The snapshot is noted in `work/nightly/untested`. The next night tests it even if nothing else has changed. If a test fails, a message appears;
  the snapshot then stays on GitHub until a corrected one is published.

## 1. What it does, in short

The idea: all work is done in a new clone. DigRepo and GitHub change only at the end, after every test has passed. If anything goes wrong before
that, both are as they were, and the next night starts afresh.

| Step | What happens |
|---|---|
| 1. `clone` | a new clone of DigRepo's `main`. Changes that are not committed are not in it |
| 2. `sync` | `sync/sync.py` in the clone: it copies the last commit of every source repository. Skipped if no copied file has changed |
| 3. `snapshot` | one commit with the clone's files; its parent is the last snapshot. If the files are the same as in the last snapshot, and GitHub has it, the run ends here |
| 4. `check_secrets` | looks for key files, encrypted model cards, private keys, access tokens and the foundry's cell names, in the files and in the history of the snapshots |
| 5. `test` | a second new clone, holding only the snapshot, as somebody gets it from GitHub: `setup.sh`, then all of `tools/test_clone.py` |
| 6. `push` | the snapshot goes to GitHub, never with force. DigRepo's own `main` is never pushed: its old commits hold a key |
| 7. `update_main` | DigRepo's `main` on g22 gets the commit of step 2 |

## 2. When it does not publish

| What happened | What the program does | What you do |
|---|---|---|
| a test failed, or the sync refused | publishes nothing; shows a message | `--status` names the test and the folder with the logs |
| something secret was found | the same | remove it in the source repository |
| GitHub, or the internet, cannot be reached | the same | nothing: the next night tries again |
| GitHub has a commit that is not one of our snapshots | the same | find out who pushed it |
| std28_lib needs a cell that DigRepo does not have yet | leaves out std28_lib, publishes the rest; shows a message | press **Update** in the dependency window (`vy sync/sync.py`), which asks you about the new cells |
| a source repository is on another branch, such as an open iteration (`iter/...`) | leaves it out, publishes the rest | nothing: it is taken when it is back on `main` |
| you have changed one of the same files in DigRepo, or committed there during the run | publishes; leaves DigRepo as it is | nothing: the next night brings it up to date |

New cells wait because of the rule that no cell becomes public by accident (`docs/sync.md`, section 1.2).

## 3. Files and settings

| File | What it is |
|---|---|
| `tools/nightly.yaml` | the settings: the GitHub address, what counts as secret, time limits, how many runs are kept, all texts |
| `tools/systemd/digrepo-nightly.timer` | when: 03:11. If g22 was off or you were logged out, it runs at the next login |
| `tools/systemd/digrepo-nightly.service` | what the timer starts |
| `tools/install_nightly.sh` | copies these two files to `~/.config/systemd/user/` and starts the timer |
| `work/nightly/result.txt` | the result of the last run; `--status` prints it |
| `work/nightly/untested` | the snapshot that `--quick` published last, until a night has tested it |
| `work/nightly/logs/<date and time>/` | the output of every step, one file each. They are kept |
| `work/nightly/runs/<date and time>/` | the two clones of a run |

**It deletes old runs.** The clones of a run take 2.4 GB. The last 2 runs are kept (`keep`), and older folders in `work/nightly/runs` are
deleted, but only those whose name is a date and time as this program writes it.

The nightly snapshots are not added to the table in `docs/Test_DigRepo.md`: that would be a change every night. On g22 this lists them all:

```sh
git log --format='%h %ad %s' --date=short refs/snapshots/github
```

## 4. What every subroutine does

| Line | Subroutine | What it does |
|---:|---|---|
| 34 | `Stop` | A step failed: nothing is published. |
| 38 | `Night` | One run. root: DigRepo; sources: {name: folder} of the source repositories; publish: False for --try; quick: True for --quick. |
| 54 | `Night.say` | Adds a line to result.txt and prints it. |
| 59 | `Night.environment` | The environment of every command: Swift, Julia and Rust can be found, and git and ssh never ask for anything. |
| 66 | `Night.command` | Run args in folder with its output in logs/<step>.log. (exit status, output); Stop unless the status is in good. |
| 81 | `Night.git` | A git command's output; Stop with its error unless its exit status is in good. |
| 89 | `Night.clone` | Step 1: a new clone of DigRepo's committed main. |
| 100 | `Night.usable_sources` | The sources whose repository is on its main branch: an open iteration must not be published. |
| 111 | `Night.sync` | Step 2: sync/sync.py in the clone. Cells that are new to DigRepo wait for the designer; the rest goes on. |
| 131 | `Night.snapshot` | Step 3: (the snapshot of the clone's files, whether it is new). Its parent is the last snapshot. |
| 141 | `Night.check_secrets` | Step 4: Stop if the snapshot, or the history that is pushed with it, holds something secret. |
| 152 | `Night.test` | Step 5: all tests, in another new clone that holds only the snapshot, as a user of GitHub gets it. |
| 164 | `Night.on_github` | The commit GitHub has now ('' for an empty repository). |
| 168 | `Night.push` | Step 6: the snapshot goes to GitHub, never with force, and never DigRepo's main. |
| 173 | `Night.update_main` | Step 7: DigRepo's main gets the sync's commit, if nothing has happened there meanwhile. Never a Stop. |
| 187 | `Night.tidy` | Delete the oldest run folders, made by this program, beyond `keep`. |
| 194 | `Night.quick_steps` | --quick: steps 1, 3, 4 and 6 only; the first line of the result. |
| 211 | `Night.is_untested` | Whether --quick published this snapshot and no night has tested it yet. |
| 215 | `Night.steps` | The whole job; the first line of the result. |
| 234 | `Night.run` | All steps, result.txt, and a message on the screen if the designer is needed. The exit status. |
| 254 | `Night.notify` | A message on the screen that stays until it is clicked. Without a screen: nothing. |
| 263 | `show_status` | Print result.txt of the last run on the publishing machine. |
| 276 | `main` | Reads the options, makes sure that only g22 publishes and that only one run goes at a time, and starts the run. |

The document has no line-by-line part and no worked example with numbers: the program only runs other programs, in the order of section 1.

## 5. Checks of the program itself

`tests/test_nightly.py` runs it on small made-up repositories, with a folder in place of GitHub: a change that is published, nothing new, a failed
test, a refused sync, new cells, a source on another branch, secrets, GitHub out of reach, a foreign commit on GitHub, open work in DigRepo, `--quick`, and the
deletion of old runs. It is one of DigRepo's own tests, so every sync runs it too.
