#!/usr/bin/env python3
"""
git_util.py — interactive wrapper for common git operations.

Usage:
    python git_util.py <command>
    python git_util.py help <command>        ← detailed help for one command
    python git_util.py help <command> link   ← open git-scm.com reference in browser
    python git_util.py help <command> desc   ← open Atlassian tutorial overview in browser

Commands:
    status   (st)    Show working tree status
    log      (lg)    Show recent commit log
    diff     (df)    Show unstaged or staged diff
    add      (ad)    Stage files interactively
    commit   (cm)    Stage and commit with a message
    push     (ps)    Push current branch to origin
    pull     (pl)    Pull from origin
    branch   (br)    List, create, or switch branches
    merge    (mg)    Merge a branch into current
    stash    (sh)    Stash or pop changes
    reset    (rs)    Unstage files or discard changes
    tag      (tg)    List or create tags
    remote   (rm)    Show or set remote URL
    sync             commit + push in one step
    help     (?)     Show this help
                     help <cmd>        — detailed help for one command
                     help <cmd> link   — open git-scm.com reference in browser
                     help <cmd> desc   — open Atlassian tutorial overview in browser
"""

# ─────────────────────────── per-command help ───────────────────────────

DETAILED_HELP = {
    'status': """\
status (st) — Show working tree status
  Runs: git status
  Shows which files are modified, staged, or untracked.
  No interactive prompts.
""",

    'log': """\
log (lg) — Show recent commit history
  Prompts: number of commits to display (default 15)
  Runs: git log --oneline --decorate --graph -N
  Shows a compact one-line-per-commit graph with branch/tag labels.
""",

    'diff': """\
diff (df) — Show changes as a patch
  Prompts: which changes to show —
    (u) unstaged   changes in working tree not yet staged   [git diff]
    (s) staged     changes staged and ready to commit       [git diff --staged]
    (a) all        all changes vs the last commit           [git diff HEAD]
  Default: unstaged (u).
""",

    'add': """\
add (ad) — Stage files for the next commit
  Shows current status, then prompts for what to stage:
    .        stage every modified/new/deleted file      [git add .]
    -p       interactive patch mode — stage by hunk    [git add -p]
    <names>  space-separated file/directory paths      [git add <names>]
  Prints the updated status after staging.
""",

    'commit': """\
commit (cm) — Record staged changes as a new commit
  If nothing is staged, offers to stage all tracked modified files first
  (equivalent to: git add -u).
  Prompts for a commit message; aborts on empty message.
  Tip: use 'sync' to stage + commit + push in one flow.
""",

    'push': """\
push (ps) — Upload the current branch to a remote
  Prompts: remote name (default: origin).
  Runs: git push <remote> <current-branch>
  Does NOT force-push. Use the shell directly if you need --force.
""",

    'pull': """\
pull (pl) — Download and merge changes from a remote
  Prompts: remote name (default: origin).
  Runs: git pull <remote> <current-branch>
  If there are local changes, git may ask you to stash or merge them first.
""",

    'branch': """\
branch (br) — Manage branches
  Prompts for an action:
    (l) list    show all local and remote branches    [git branch -a]
    (c) create  make a new branch from a base commit  [git checkout -b <name> <base>]
    (s) switch  check out an existing branch          [git checkout <name>]
    (d) delete  delete a branch
                  safe delete (must be merged): git branch -d <name>
                  force delete (any state):     git branch -D <name>
  Default: list (l).
""",

    'merge': """\
merge (mg) — Merge another branch into the current branch
  Shows all local branches, then prompts for the branch to merge in.
  Runs: git merge <branch>
  Resolve any conflicts in your editor, then use 'add' and 'commit' to finish.
""",

    'stash': """\
stash (sh) — Temporarily shelve (or restore) uncommitted changes
  Prompts for an action:
    (s) stash   save working-tree changes to the stash stack  [git stash push]
                  optionally prompts for a descriptive message
    (p) pop     restore a stash and remove it from the stack  [git stash pop stash@{N}]
    (l) list    show all saved stashes                        [git stash list]
    (d) drop    permanently delete one stash                  [git stash drop stash@{N}]
  Default: stash (s).
  Note: stashed changes are NOT committed — they are local only.
""",

    'reset': """\
reset (rs) — Undo staging or discard changes
  Prompts for an action:
    (u) unstage   move staged files back to unstaged          [git reset HEAD <files>]
    (d) discard   throw away working-tree changes — PERMANENT [git checkout -- <files>]
                    use '.' to discard all modified tracked files
    (h) hard      move HEAD back N commits, discard everything [git reset --hard HEAD~N]
                    N=0 just discards staged + unstaged changes
  Default: unstage (u).
  WARNING: 'discard' and 'hard' cannot be undone — always confirm first.
""",

    'tag': """\
tag (tg) — Label a specific commit with a version name
  Prompts for an action:
    (l) list    show all tags sorted by version               [git tag --sort=-version:refname]
    (c) create  make a new tag at HEAD
                  with message → annotated tag                [git tag -a <name> -m <msg>]
                  no message   → lightweight tag              [git tag <name>]
                  offers to push the tag to origin            [git push origin <name>]
    (d) delete  remove a tag locally and optionally on origin [git tag -d / git push --delete]
  Default: list (l).
""",

    'remote': """\
remote (rm) — View or configure remote repositories
  Prompts for an action:
    (s) show    list all remotes and their URLs               [git remote -v]
    (u) set URL change the URL of an existing remote          [git remote set-url <name> <url>]
    (a) add     register a new remote                         [git remote add <name> <url>]
  Default: show (s).
""",

    'sync': """\
sync — Stage, commit, and push in one step
  Workflow:
    1. Shows current status.
    2. Prompts: stage (a)ll changes or list specific files.
    3. Prompts for a commit message.
    4. Commits.
    5. Prompts for remote (default: origin), then pushes.
  Aborts at any step if there is nothing to do or the message is empty.
  Equivalent to: add → commit → push, without leaving the utility.
""",
}

import sys
import os
import subprocess
import shutil
import webbrowser

# ─────────────────────────── doc URLs ───────────────────────────

DOC_URLS = {
    'status': 'https://git-scm.com/docs/git-status',
    'log':    'https://git-scm.com/docs/git-log',
    'diff':   'https://git-scm.com/docs/git-diff',
    'add':    'https://git-scm.com/docs/git-add',
    'commit': 'https://git-scm.com/docs/git-commit',
    'push':   'https://git-scm.com/docs/git-push',
    'pull':   'https://git-scm.com/docs/git-pull',
    'branch': 'https://git-scm.com/docs/git-branch',
    'merge':  'https://git-scm.com/docs/git-merge',
    'stash':  'https://git-scm.com/docs/git-stash',
    'reset':  'https://git-scm.com/docs/git-reset',
    'tag':    'https://git-scm.com/docs/git-tag',
    'remote': 'https://git-scm.com/docs/git-remote',
    'sync':   'https://git-scm.com/docs/git-push',
}

DESC_URLS = {
    'status': 'https://www.atlassian.com/git/tutorials/inspecting-a-repository',
    'log':    'https://www.atlassian.com/git/tutorials/git-log',
    'diff':   'https://www.atlassian.com/git/tutorials/saving-changes/git-diff',
    'add':    'https://www.atlassian.com/git/tutorials/saving-changes',
    'commit': 'https://www.atlassian.com/git/tutorials/saving-changes/git-commit',
    'push':   'https://www.atlassian.com/git/tutorials/syncing/git-push',
    'pull':   'https://www.atlassian.com/git/tutorials/syncing/git-pull',
    'branch': 'https://www.atlassian.com/git/tutorials/using-branches',
    'merge':  'https://www.atlassian.com/git/tutorials/using-branches/git-merge',
    'stash':  'https://www.atlassian.com/git/tutorials/saving-changes/git-stash',
    'reset':  'https://www.atlassian.com/git/tutorials/undoing-changes/git-reset',
    'tag':    'https://www.atlassian.com/git/tutorials/inspecting-a-repository/git-tag',
    'remote': 'https://www.atlassian.com/git/tutorials/syncing',
    'sync':   'https://www.atlassian.com/git/tutorials/syncing',
}

# ─────────────────────────── helpers ───────────────────────────

def run(cmd, capture=False, check=False):
    """Run a shell command list; stream output unless capture=True."""
    sys.stdout.flush()
    if capture:
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout.strip(), result.returncode
    else:
        result = subprocess.run(cmd)
        return None, result.returncode

def git(*args, capture=False):
    return run(['git'] + list(args), capture=capture)

def ask(prompt, default=None):
    """Prompt the user; return stripped input (or default if blank)."""
    suffix = f' [{default}]' if default else ''
    try:
        val = input(f'{prompt}{suffix}: ').strip()
    except (EOFError, KeyboardInterrupt):
        print()
        sys.exit(0)
    return val if val else default

def confirm(prompt):
    """Y/n confirmation; returns True for yes."""
    ans = ask(f'{prompt} [y/N]', default='n').lower()
    return ans in ('y', 'yes')

def header(title):
    print(f'\n── {title} ──')

def current_branch():
    out, _ = git('rev-parse', '--abbrev-ref', 'HEAD', capture=True)
    return out

def separator():
    w = shutil.get_terminal_size((80, 24)).columns
    print('─' * min(w, 80))

# ─────────────────────────── commands ───────────────────────────

def cmd_status(_args):
    header('Git Status')
    git('status')

def cmd_log(_args):
    header('Recent Commits')
    n = ask('Number of commits to show', default='15')
    try:
        n = int(n)
    except ValueError:
        n = 15
    git('log', '--oneline', '--decorate', '--graph', f'-{n}')

def cmd_diff(_args):
    header('Diff')
    choice = ask('Show (u)nstaged, (s)taged, or (a)ll?', default='u').lower()
    if choice.startswith('s'):
        git('diff', '--staged')
    elif choice.startswith('a'):
        git('diff', 'HEAD')
    else:
        git('diff')

def cmd_add(_args):
    header('Stage Files')
    # Show current status first
    out, _ = git('status', '--short', capture=True)
    if not out:
        print('Nothing to stage — working tree is clean.')
        return
    print(out)
    separator()
    print('Enter file paths to stage (space-separated), or:')
    print('  .   to stage everything')
    print('  -p  to stage interactively (patch mode)')
    choice = ask('Files').strip()
    if not choice:
        print('Nothing staged.')
        return
    if choice == '.':
        git('add', '.')
    elif choice == '-p':
        git('add', '-p')
    else:
        files = choice.split()
        git('add', *files)
    out2, _ = git('status', '--short', capture=True)
    print('\nStaged:')
    print(out2)

def cmd_commit(_args):
    header('Commit')
    # Show what is staged
    staged, _ = git('diff', '--staged', '--stat', capture=True)
    if not staged:
        print('Nothing is staged. Stage files first (use: add).')
        if confirm('Stage all modified/new tracked files now?'):
            git('add', '-u')
            staged, _ = git('diff', '--staged', '--stat', capture=True)
            if not staged:
                print('Still nothing staged — nothing to commit.')
                return
        else:
            return
    print('Staged changes:')
    print(staged)
    separator()
    msg = ask('Commit message')
    if not msg:
        print('Aborted — empty commit message.')
        return
    git('commit', '-m', msg)

def cmd_push(_args):
    header('Push')
    branch = current_branch()
    remote = ask('Remote', default='origin')
    print(f'Pushing branch "{branch}" to "{remote}"...')
    git('push', remote, branch)

def cmd_pull(_args):
    header('Pull')
    branch = current_branch()
    remote = ask('Remote', default='origin')
    print(f'Pulling "{remote}/{branch}"...')
    git('pull', remote, branch)

def cmd_branch(_args):
    header('Branches')
    print('(l) list    (c) create    (s) switch    (d) delete')
    choice = ask('Action', default='l').lower()

    if choice.startswith('l'):
        git('branch', '-a')

    elif choice.startswith('c'):
        name = ask('New branch name')
        if not name:
            print('Aborted.')
            return
        base = ask('Base branch or commit', default=current_branch())
        git('checkout', '-b', name, base)

    elif choice.startswith('s'):
        out, _ = git('branch', capture=True)
        print(out)
        name = ask('Branch to switch to')
        if not name:
            print('Aborted.')
            return
        git('checkout', name)

    elif choice.startswith('d'):
        out, _ = git('branch', capture=True)
        print(out)
        name = ask('Branch to delete')
        if not name:
            print('Aborted.')
            return
        force = confirm('Force delete (even if unmerged)?')
        flag = '-D' if force else '-d'
        git('branch', flag, name)

def cmd_merge(_args):
    header('Merge')
    out, _ = git('branch', capture=True)
    print(out)
    current = current_branch()
    name = ask('Branch to merge into current branch ({})'.format(current))
    if not name:
        print('Aborted.')
        return
    git('merge', name)

def cmd_stash(_args):
    header('Stash')
    print('(s) stash changes    (p) pop latest    (l) list    (d) drop')
    choice = ask('Action', default='s').lower()

    if choice.startswith('s'):
        msg = ask('Stash message (optional)', default='')
        if msg:
            git('stash', 'push', '-m', msg)
        else:
            git('stash', 'push')

    elif choice.startswith('p'):
        out, _ = git('stash', 'list', capture=True)
        if not out:
            print('No stashes to pop.')
            return
        print(out)
        idx = ask('Stash index to pop', default='0')
        git('stash', 'pop', f'stash@{{{idx}}}')

    elif choice.startswith('l'):
        git('stash', 'list')

    elif choice.startswith('d'):
        out, _ = git('stash', 'list', capture=True)
        if not out:
            print('No stashes.')
            return
        print(out)
        idx = ask('Stash index to drop', default='0')
        if confirm(f'Drop stash@{{{idx}}}?'):
            git('stash', 'drop', f'stash@{{{idx}}}')

def cmd_reset(_args):
    header('Reset / Unstage')
    print('(u) unstage staged files    (d) discard working-tree changes    (h) hard reset to HEAD')
    choice = ask('Action', default='u').lower()

    if choice.startswith('u'):
        staged, _ = git('diff', '--staged', '--name-only', capture=True)
        if not staged:
            print('Nothing is staged.')
            return
        print('Staged files:')
        print(staged)
        files = ask('Files to unstage (space-separated, or . for all)', default='.')
        if files == '.':
            git('reset', 'HEAD')
        else:
            git('reset', 'HEAD', '--', *files.split())

    elif choice.startswith('d'):
        out, _ = git('status', '--short', capture=True)
        print(out)
        files = ask('Files to discard (space-separated, or . for all modified tracked)')
        if not files:
            print('Aborted.')
            return
        if confirm(f'Discard changes to: {files}? This CANNOT be undone.'):
            if files == '.':
                git('checkout', '--', '.')
            else:
                git('checkout', '--', *files.split())

    elif choice.startswith('h'):
        n = ask('How many commits to reset (hard reset to HEAD~N)', default='0')
        try:
            n = int(n)
        except ValueError:
            n = 0
        target = 'HEAD' if n == 0 else f'HEAD~{n}'
        if confirm(f'Hard reset to {target}? Staged and unstaged changes will be lost.'):
            git('reset', '--hard', target)

def cmd_tag(_args):
    header('Tags')
    print('(l) list    (c) create    (d) delete')
    choice = ask('Action', default='l').lower()

    if choice.startswith('l'):
        git('tag', '--sort=-version:refname')

    elif choice.startswith('c'):
        name = ask('Tag name (e.g. v1.0.0)')
        if not name:
            print('Aborted.')
            return
        msg = ask('Annotation message (leave blank for lightweight tag)', default='')
        if msg:
            git('tag', '-a', name, '-m', msg)
        else:
            git('tag', name)
        if confirm('Push tag to origin?'):
            git('push', 'origin', name)

    elif choice.startswith('d'):
        git('tag')
        name = ask('Tag to delete')
        if not name:
            print('Aborted.')
            return
        git('tag', '-d', name)
        if confirm('Delete tag on origin too?'):
            git('push', 'origin', '--delete', name)

def cmd_remote(_args):
    header('Remote')
    print('(s) show remotes    (u) set URL    (a) add remote')
    choice = ask('Action', default='s').lower()

    if choice.startswith('s'):
        git('remote', '-v')

    elif choice.startswith('u'):
        git('remote', '-v')
        name = ask('Remote name', default='origin')
        url = ask('New URL')
        if url:
            git('remote', 'set-url', name, url)

    elif choice.startswith('a'):
        name = ask('Remote name', default='origin')
        url = ask('Remote URL')
        if url:
            git('remote', 'add', name, url)

def cmd_sync(_args):
    """Convenience: stage all, commit, push."""
    header('Sync (add all → commit → push)')

    # Show status
    out, _ = git('status', '--short', capture=True)
    if not out:
        print('Working tree is clean. Nothing to sync.')
        return
    print(out)
    separator()

    # Stage
    what = ask('Stage (a)ll changes, or list specific files', default='a').lower()
    if what.startswith('a'):
        git('add', '-A')
    else:
        git('add', *what.split())

    # Commit
    staged, _ = git('diff', '--staged', '--stat', capture=True)
    if not staged:
        print('Nothing staged after add. Aborting.')
        return
    print(staged)
    msg = ask('Commit message')
    if not msg:
        print('Aborted — empty message.')
        return
    _, rc = git('commit', '-m', msg)
    if rc != 0:
        print('Commit failed. Not pushing.')
        return

    # Push
    branch = current_branch()
    remote = ask('Remote', default='origin')
    git('push', remote, branch)

def cmd_help(args):
    if args:
        canonical = ALIAS_MAP.get(args[0].lower(), args[0].lower())
        if len(args) > 1 and args[1].lower() in ('link', 'desc'):
            sub = args[1].lower()
            url = (DOC_URLS if sub == 'link' else DESC_URLS).get(canonical)
            if url:
                label = 'reference' if sub == 'link' else 'overview'
                print(f'Opening {label} for "{canonical}": {url}')
                webbrowser.open(url)
            else:
                print(f'No {sub} URL for "{canonical}".')
            return
        text = DETAILED_HELP.get(canonical)
        if text:
            print(text)
        else:
            print(f'No detailed help for "{args[0]}". Known commands:')
            print('  ' + '  '.join(sorted(DETAILED_HELP)))
    else:
        print(__doc__)

# ─────────────────────────── dispatch ───────────────────────────

# Maps short aliases → canonical command name (for help lookup)
ALIAS_MAP = {
    'st': 'status', 'lg': 'log',    'df': 'diff',   'ad': 'add',
    'cm': 'commit', 'ps': 'push',   'pl': 'pull',   'br': 'branch',
    'mg': 'merge',  'sh': 'stash',  'rs': 'reset',  'tg': 'tag',
    'rm': 'remote', '?':  'help',
}

COMMANDS = {
    'status':  cmd_status,   'st': cmd_status,
    'log':     cmd_log,      'lg': cmd_log,
    'diff':    cmd_diff,     'df': cmd_diff,
    'add':     cmd_add,      'ad': cmd_add,
    'commit':  cmd_commit,   'cm': cmd_commit,
    'push':    cmd_push,     'ps': cmd_push,
    'pull':    cmd_pull,     'pl': cmd_pull,
    'branch':  cmd_branch,   'br': cmd_branch,
    'merge':   cmd_merge,    'mg': cmd_merge,
    'stash':   cmd_stash,    'sh': cmd_stash,
    'reset':   cmd_reset,    'rs': cmd_reset,
    'tag':     cmd_tag,      'tg': cmd_tag,
    'remote':  cmd_remote,   'rm': cmd_remote,
    'sync':    cmd_sync,
    'help':    cmd_help,     '?':  cmd_help,
}

def main():
    if len(sys.argv) < 2:
        print('Usage: python git_util.py <command>')
        print('Commands:', '  '.join(sorted({k for k in COMMANDS if len(k) > 2})))
        print('Run "python git_util.py help" for details.')
        sys.exit(1)

    cmd = sys.argv[1].lower()
    args = sys.argv[2:]

    if cmd not in COMMANDS:
        print(f'Unknown command: {cmd!r}')
        print('Known commands:', ', '.join(sorted({k for k in COMMANDS if len(k) > 2})))
        sys.exit(1)

    # Make sure we are in a git repo
    _, rc = git('rev-parse', '--git-dir', capture=True)
    if rc != 0:
        print('Error: not inside a git repository.')
        sys.exit(1)

    COMMANDS[cmd](args)

if __name__ == '__main__':
    main()
