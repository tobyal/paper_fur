"""Standard-library server helper for sync_paper.ps1; run from the existing repo."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import zipfile

REMOTE = 'origin'
BRANCH = 'main'

def git(*args, data=None, ok=(0,), cwd=None):
    p = subprocess.run(['git', *args], input=data, capture_output=True, cwd=cwd)
    if p.returncode not in ok:
        raise RuntimeError(f'git {args[0]} failed: ' + p.stderr.decode('utf-8', 'replace').strip())
    return p.stdout


def destination(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or any(x in ('.', '..', '.git') for x in p.parts) or str(p) != name:
        raise ValueError(f'Invalid relative paper path: {name!r}')
    target = Path.cwd() / 'paper' / p
    for parent in [target, *target.parents]:
        if parent == Path.cwd():
            break
        if parent.is_symlink():
            raise ValueError(f'Server symlink is not a sync destination: {parent}')
    return target


def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def preflight():
    if Path(git('rev-parse', '--show-toplevel').decode().strip()).resolve() != Path.cwd().resolve():
        raise RuntimeError('Run from the existing repository root.')
    if git('diff', '--cached', '--name-only').strip():
        raise RuntimeError('Server Git index contains staged changes. Commit or unstage them separately; sync leaves them untouched.')
    git('remote', 'get-url', REMOTE)
    tracked = git('ls-files', '-z', '--', 'paper').decode().split('\0')
    if any('submission' in PurePosixPath(p).parts for p in tracked):
        raise RuntimeError('A submission file is already tracked. Resolve it explicitly before syncing.')
    return BRANCH, REMOTE, 'refs/heads/' + BRANCH


def publication_worktree():
    """Publish from main's history without checking out or merging the research branch."""
    ref = f'refs/remotes/{REMOTE}/{BRANCH}'
    git('fetch', '--no-tags', REMOTE, f'refs/heads/{BRANCH}:{ref}')
    common = Path(git('rev-parse', '--git-common-dir').decode().strip()).resolve()
    work = common / 'paper-sync-main'
    if not work.exists():
        git('worktree', 'add', '--detach', '--no-checkout', str(work), ref)
        git('sparse-checkout', 'set', '--no-cone', '/paper/', '/.gitignore', '/.gitattributes', '/prompt.md', cwd=work)
        git('checkout', '--detach', ref, cwd=work)
    if work.is_symlink() or Path(git('rev-parse', '--git-common-dir', cwd=work).decode().strip()).resolve() != common:
        raise RuntimeError(f'Unexpected publication worktree: {work}')
    if git('status', '--porcelain', '--untracked-files=all', cwd=work).strip():
        raise RuntimeError(f'Publication worktree has unfinished changes: {work}. Resolve them before retrying.')
    head = git('rev-parse', 'HEAD', cwd=work).decode().strip()
    upstream = git('rev-parse', ref).decode().strip()
    ancestor = git('merge-base', head, upstream).decode().strip()
    if ancestor == head:
        git('checkout', '--detach', ref, cwd=work)
    elif ancestor == upstream:
        pending = git('log', ref + '..HEAD', '--format=', '--name-only', '-z', cwd=work).decode().split('\0')
        if any(p.strip() and not p.strip().startswith('paper/') for p in pending):
            raise RuntimeError('Publication worktree has unpushed non-paper changes; resolve them explicitly.')
    else:
        raise RuntimeError(f'Publication history diverged from {REMOTE}/{BRANCH}; no automatic merge or force push.')
    tracked = git('ls-files', '-z', '--', 'paper', cwd=work).decode().split('\0')
    if any('submission' in PurePosixPath(p).parts for p in tracked):
        raise RuntimeError('Target main already tracks submission files; resolve explicitly.')
    return work


def run(action, manifest_path, archive='-'):
    manifest = json.loads(Path(manifest_path).read_text(encoding='utf-8-sig'))
    files = {f['path']: f['sha256'] for f in manifest['files']}
    if len(files) != len(manifest['files']):
        raise ValueError('Duplicate manifest paths.')
    for name in [*files, *manifest['directories']]:
        destination(name)
    branch, remote, target = preflight()
    changed = [name for name, sha in files.items() if not destination(name).is_file() or digest(destination(name)) != sha]
    if action == 'inspect':
        return dict(branch=branch, changed=changed)
    if action != 'sync':
        raise ValueError('Expected inspect or sync.')
    initial_head = git('rev-parse', 'HEAD')
    payload = {}
    if archive != '-':
        with zipfile.ZipFile(archive) as z:
            if len(z.namelist()) != len(set(z.namelist())):
                raise ValueError('Duplicate ZIP entries.')
            for name in z.namelist():
                if name not in files:
                    raise ValueError(f'Unexpected ZIP entry: {name}')
                payload[name] = z.read(name)
                if hashlib.sha256(payload[name]).hexdigest() != files[name]:
                    raise RuntimeError(f'Local file changed during sync: {name}; rerun.')
    if set(changed) - set(payload):
        raise RuntimeError('Server files changed after comparison; rerun sync.')
    (Path.cwd() / 'paper').mkdir(exist_ok=True)
    for name in manifest['directories']:
        destination(name).mkdir(parents=True, exist_ok=True)
    for name, content in payload.items():
        dest = destination(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
            temp = Path(f.name)
            f.write(content)
        try:
            temp.chmod(dest.stat().st_mode if dest.exists() else 0o644)
            os.replace(temp, dest)
        finally:
            temp.unlink(missing_ok=True)
    if any(digest(destination(name)) != sha for name, sha in files.items()):
        raise RuntimeError('Final server hashes do not match the local manifest; no commit made.')
    paths = ['paper/' + name for name in files]
    ignored = set(git('check-ignore', '-z', '--stdin', data=('\0'.join(paths) + '\0').encode(), ok=(0, 1)).decode().strip('\0').split('\0')) if paths else set()
    if any('submission' in PurePosixPath(p).parts and p not in ignored for p in paths):
        raise RuntimeError('submission is not fully ignored by Git; no commit made.')
    eligible = [p for p in paths if p not in ignored]
    preflight()
    if git('rev-parse', 'HEAD') != initial_head:
        raise RuntimeError('Source branch changed during sync; no commit made. Rerun.')
    work = publication_worktree()
    # Only local-manifest, non-ignored files enter the main publication worktree.
    for p in [*eligible, *('paper/' + name for name in manifest['directories'])]:
        for parent in [work / p, *(work / p).parents]:
            if parent == work:
                break
            if parent.is_symlink():
                raise RuntimeError(f'Publication symlink is not a destination: {parent}')
    for name in manifest['directories']:
        if 'submission' not in PurePosixPath(name).parts:
            (work / 'paper' / name).mkdir(parents=True, exist_ok=True)
    for p in eligible:
        target_path = work / p
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path.cwd() / p, target_path)
    target_ignored = set(git('check-ignore', '-z', '--stdin', data=('\0'.join(paths) + '\0').encode(), ok=(0, 1), cwd=work).decode().strip('\0').split('\0')) if paths else set()
    if any('submission' in PurePosixPath(p).parts and p not in target_ignored for p in paths):
        raise RuntimeError('main must recursively ignore submission before publishing.')
    eligible = [p for p in eligible if p not in target_ignored]
    committed = False
    if eligible:
        with tempfile.NamedTemporaryFile() as spec:
            spec.write(('\0'.join(':(literal)' + p for p in eligible) + '\0').encode())
            spec.flush()
            arg = '--pathspec-from-file=' + spec.name
            git('add', arg, '--pathspec-file-nul', cwd=work)
            if git('diff', '--cached', '--name-only', '--', 'paper', cwd=work).strip():
                # --only prevents unrelated index entries from entering this commit.
                git('commit', '--only', '-m', manifest['message'], arg, '--pathspec-file-nul', cwd=work)
                committed = True
    commit = git('rev-parse', 'HEAD', cwd=work).decode().strip()
    git('push', remote, 'HEAD:' + target, cwd=work)
    return dict(uploaded=len(payload), commit_action='committed' if committed else 'no Git changes; no empty commit', commit=commit, remote=remote, branch=branch)


if __name__ == '__main__':
    try:
        print(json.dumps(run(*sys.argv[1:]), ensure_ascii=True))
    except Exception as error:
        print('PAPER SYNC ERROR: ' + str(error), file=sys.stderr)
        sys.exit(1)
