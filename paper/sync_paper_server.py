"""Standard-library server helper for sync_paper.ps1; run from the existing repo."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import zipfile


def git(*args, data=None, ok=(0,)):
    p = subprocess.run(['git', *args], input=data, capture_output=True)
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
    branch = git('symbolic-ref', '--quiet', '--short', 'HEAD').decode().strip()
    remote = git('config', '--get', f'branch.{branch}.remote').decode().strip()
    target = git('config', '--get', f'branch.{branch}.merge').decode().strip()
    if remote == '.' or not target.startswith('refs/heads/'):
        raise RuntimeError('Current branch needs an existing remote branch upstream.')
    ahead = git('log', '@{u}..HEAD', '--format=', '--name-only', '-z').decode().split('\0')
    if any(p.strip() and not p.strip().startswith('paper/') for p in ahead):
        raise RuntimeError('Current branch has unpushed changes outside paper/. Push or resolve those separately first.')
    tracked = git('ls-files', '-z', '--', 'paper').decode().split('\0')
    if any('submission' in PurePosixPath(p).parts for p in tracked):
        raise RuntimeError('A submission file is already tracked. Resolve it explicitly before syncing.')
    return branch, remote, target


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
    preflight()  # Recheck the index immediately before staging.
    if git('rev-parse', 'HEAD') != initial_head:
        raise RuntimeError('Branch changed during sync; no commit made. Rerun.')
    committed = False
    if eligible:
        with tempfile.NamedTemporaryFile() as spec:
            spec.write(('\0'.join(':(literal)' + p for p in eligible) + '\0').encode())
            spec.flush()
            arg = '--pathspec-from-file=' + spec.name
            git('add', arg, '--pathspec-file-nul')
            if git('diff', '--cached', '--name-only', '--', 'paper').strip():
                # --only prevents unrelated index entries from entering this commit.
                git('commit', '--only', '-m', manifest['message'], arg, '--pathspec-file-nul')
                committed = True
    commit = git('rev-parse', 'HEAD').decode().strip()
    preflight()  # Never push an intervening unrelated commit or staged work.
    if git('rev-parse', 'HEAD').decode().strip() != commit:
        raise RuntimeError('Branch changed before push; stopped.')
    git('push', remote, 'HEAD:' + target)
    return dict(uploaded=len(payload), commit_action='committed' if committed else 'no file changes; no empty commit', commit=commit, remote=remote, branch=branch)


if __name__ == '__main__':
    try:
        print(json.dumps(run(*sys.argv[1:]), ensure_ascii=True))
    except Exception as error:
        print('PAPER SYNC ERROR: ' + str(error), file=sys.stderr)
        sys.exit(1)
