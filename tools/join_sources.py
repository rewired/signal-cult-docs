"""Assemble a fresh, local-only Git snapshot for manuals, examples and Patchport."""
import argparse
from pathlib import Path
import subprocess as sp
import json

def git(root, *args, data=None):
    return sp.check_output(['git', '-C', str(root), *args], input=data)

def copy_lfs(source, target, revision):
    """Populate only referenced LFS objects, without any network fallback."""
    import hashlib
    import shutil
    def media(repo):
        env = git(repo, 'lfs', 'env').decode().splitlines()
        return Path(next(x.split('=',1)[1] for x in env if x.startswith('LocalMediaDir=')))
    src, dst = media(source), media(target)
    count = total = 0
    for line in git(source, 'lfs', 'ls-files', '--long', revision).decode().splitlines():
        oid = line.split()[0]
        if len(oid) != 64 or not all(c in '0123456789abcdef' for c in oid):
            raise ValueError('Invalid LFS object ID')
        path = Path(oid[:2],oid[2:4],oid)
        obj = src/path
        if not obj.exists() or hashlib.sha256(obj.read_bytes()).hexdigest() != oid:
            raise ValueError(f'Missing or corrupt LFS object {oid}')
        (dst/path).parent.mkdir(parents=True,exist_ok=True)
        if not (dst/path).exists():
            shutil.copyfile(obj,dst/path)
        if hashlib.sha256((dst/path).read_bytes()).hexdigest() != oid:
            raise ValueError(f'Corrupt destination LFS object {oid}')
        count += 1
        total += obj.stat().st_size
    print(f'{count} LFS files, {total} bytes')

def join(out, sources, pins):
    out.mkdir(parents=True, exist_ok=False)
    git(out, 'init', '-q', '-b', 'build/assembled')
    git(out, 'lfs', 'install', '--local')
    revisions = {}
    files = {}
    for part, repo in sources.items():
        ref = pins.get(part, 'HEAD')
        revision = git(repo, 'rev-parse', '--verify', ref+'^{commit}').decode().strip()
        if Path(git(repo, 'rev-parse', '--show-toplevel').decode().strip()).resolve() != repo.resolve():
            raise ValueError(f'Expected the root of a Git checkout at {repo}')
        revisions[part] = revision
        git(out, 'fetch', '-q', '--no-tags', str(repo.resolve()), revision)
        copy_lfs(repo, out, revision)
        for record in git(out, 'ls-tree', '-rz', revision).split(b'\0'):
            if not record:
                continue
            path = record.split(b'\t', 1)[1]
            if path == b'README.md' and part != 'rack':
                continue
            if path in files and files[path] != record:
                raise ValueError(f'Conflicting file {path!r} in {part}')
            files[path] = record
    git(out, 'update-index', '-z', '--index-info', data=b''.join(files[k]+b'\0' for k in sorted(files)))
    git(out, 'checkout-index', '--all', '--index')
    git(out, 'diff-files', '--quiet')
    git(out, 'commit', '-q', '-m', 'Assemble local source snapshot', '-m', json.dumps(revisions, sort_keys=True))
    git(out, 'lfs', 'fsck', '--objects')
    print(json.dumps(revisions, indent=2))

if __name__ == '__main__':
    docs = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--heads', action='store_true', help='Use the currently checked out commits instead of the recorded versions')
    revision = git(docs, 'rev-parse', 'HEAD').decode().strip()
    lock = json.loads(git(docs, 'show', revision+':sources.json'))['sources']
    pins = {'docs': revision}
    for name, entry in lock.items():
        sibling = docs.parent / entry['repository'].split('/')[-1]
        if not sibling.exists() and docs.name == 'refactor-split-docs':
            sibling = docs.parent / ('refactor-split-'+name)
        pins[name] = entry['revision']
        parser.add_argument('--'+name, type=Path, default=sibling)
    args = parser.parse_args()
    join(args.destination.resolve(), dict(rack=args.rack, docs=docs, patches=args.patches, patchport=args.patchport), {} if args.heads else pins)
