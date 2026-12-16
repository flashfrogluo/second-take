#!/usr/bin/env python3
"""Copy only reviewed public files. Used by release, install and update.

Unknown files are excluded. A missing listed file or a symbolic link aborts
before copying; the manifest is a file list, never executable configuration.
"""
import argparse
import fnmatch
import os
import stat
import tempfile
import tarfile
import zipfile
from pathlib import Path, PurePosixPath
import re
import shutil
import sys

MANIFEST = Path(__file__).with_name('public-files.txt')
# 文件 → 首次出现的版本。给更老的源码树打包时，这些文件本就不存在，跳过即可。
# 新增公开文件时，在这里登记它的引入版本。
INTRODUCED = {
    'SKILL.en.md': (1, 7, 5),
    'scripts/fetch_share.py': (1, 7, 5),
    'docs/assets/hero-dark.svg': (1, 7, 2),
    'docs/assets/hero-light.svg': (1, 7, 2),
    'docs/assets/social-card-en.png': (1, 7, 2),
    'scripts/package_files.py': (1, 7, 2),
    'scripts/public-files.txt': (1, 7, 2),
    'tests/test_packaging.py': (1, 7, 2),
    '.claude-plugin/marketplace.json': (1, 7, 3),
    '.codex-plugin/plugin.json': (1, 7, 3),
    '.cursor-plugin/plugin.json': (1, 7, 3),
    '.antigravity-plugin/plugin.json': (1, 7, 3),
    'tests/test_trigger.py': (1, 7, 3),
    'tests/trigger-cases.md': (1, 7, 3),
    'tests/samples/07-video-visual-elements.json': (1, 7, 3),  # 2026-10 由旧文件名改名（原 07-video-visual-elements 前身）
    'docs/assets/workflow-zh.svg': (1, 7, 3),
    'docs/assets/workflow-en.svg': (1, 7, 3),
}
# 历史上改过名的文件：装新版时顺手删掉旧名，避免同一份东西两个名字并存。
RENAMED = {
    'references/优化指令自查rubric.md': 'references/优化与检查指令自查rubric.md',
    'tests/samples/07-video-caption.json': 'tests/samples/07-video-visual-elements.json',
}


DENIED = ('corpus', 'cases', 'metrics', 'DEVLOG.md', '.git', '.env', '.env.*',
          '*backup*', '__pycache__', 'node_modules', '*.pyc', '*.log', '.DS_Store')


def public_paths(source, manifest=MANIFEST, allow_legacy=False, require_skill=True):
    source = Path(source).resolve()
    if (source / 'SKILL.md').is_symlink() or Path(manifest).is_symlink():
        raise ValueError('Symbolic link in source metadata')
    version = None
    if allow_legacy:
        match = re.search(r'^  version: "(\d+)\.(\d+)\.(\d+)"$',
                          (source / 'SKILL.md').read_text(encoding='utf-8'), re.M)
        version = tuple(map(int, match.groups())) if match else None
    result = []
    seen = set()
    for line in Path(manifest).read_text(encoding='utf-8').splitlines():
        name = line.strip()
        if not name or name.startswith('#'):
            continue
        rel = PurePosixPath(name)
        if rel.is_absolute() or '..' in rel.parts or str(rel) != name:
            raise ValueError(f'Invalid public path: {name}')
        if any(fnmatch.fnmatchcase(part, pattern) for part in rel.parts for pattern in DENIED):
            raise ValueError(f'Private/temporary path in public manifest: {name}')
        if name in seen:
            raise ValueError(f'Duplicate public path: {name}')
        seen.add(name)
        path = source
        for part in rel.parts:
            path = path / part
            if path.is_symlink():
                raise ValueError(f'Symbolic link in source: {name}')
        if not path.exists():
            if version is not None and name in INTRODUCED and version < INTRODUCED[name]:
                print(f'  — 跳过（该源码树里没有）: {name}', file=sys.stderr)
                continue
        if not path.is_file():
            raise ValueError(f'Missing public file: {name}')
        result.append(name)
    if require_skill and 'SKILL.md' not in seen:
        raise ValueError('Public manifest must contain SKILL.md')
    return result


def _stale_paths(destination, keep):
    manifest = destination / 'MANIFEST.txt'
    if manifest.exists() and not manifest.is_file():
        raise ValueError('Invalid previous manifest')
    if manifest.is_symlink():
        raise ValueError('Symbolic link in destination: MANIFEST.txt')
    previous = set(manifest.read_text(encoding='utf-8').splitlines()) if manifest.is_file() else set()
    previous.update(old for old, new in RENAMED.items() if new in keep)
    stale = []
    for name in sorted(previous - set(keep) - {'MANIFEST.txt'}):
        rel = PurePosixPath(name)
        if not rel.parts or rel.is_absolute() or '..' in rel.parts or str(rel) != name:
            raise ValueError(f'Invalid previous public path: {name}')
        stale.append(name)
    # A destination manifest is not authority to delete user files.
    # Only explicitly retired paths, including a downgrade, may be pruned.
    for name in stale:
        path = destination
        for part in PurePosixPath(name).parts:
            path = path / part
            if path.is_symlink():
                raise ValueError(f'Symbolic link in destination: {name}')
    retired = set(RENAMED) | set(INTRODUCED)
    return [name for name in stale if name in retired]


def copy_public(source, destination, manifest=MANIFEST, allow_legacy=False):
    source = Path(source).resolve()
    destination = Path(destination)
    if destination.is_symlink():
        raise ValueError('Symbolic link in destination: root')
    destination = destination.resolve()
    if source == destination or source in destination.parents or destination in source.parents:
        raise ValueError('Source and destination must be separate directories')
    names = public_paths(source, manifest, allow_legacy)
    # Never adopt new paths from a downloaded manifest automatically.
    # A newer release with additional files requires a reviewed installer.
    declared = source / 'scripts/public-files.txt'
    if allow_legacy and declared.is_file():
        listed = {s.strip() for s in declared.read_text(encoding='utf-8').splitlines()
                  if s.strip() and not s.strip().startswith('#')}
        if listed != set(names):
            raise ValueError('Package file list differs from this installer. '
                             'Use the matching source checkout in a fresh directory.')
    if destination.exists() and not destination.is_dir():
        raise ValueError('Destination must be a directory')
    # Preflight every destination so a symlink cannot redirect an overwrite.
    stale_names = _stale_paths(destination, names)
    for name in names + ['MANIFEST.txt'] + stale_names:
        path = destination
        parts = PurePosixPath(name).parts
        for i, part in enumerate(parts):
            path = path / part
            if path.is_symlink():
                raise ValueError(f'Symbolic link in destination: {name}')
            if path.exists() and (path.is_dir() if i == len(parts)-1 else not path.is_dir()):
                raise ValueError(f'Conflicting destination path: {name}')
            if i == len(parts)-1 and path.exists() and not path.is_file():
                raise ValueError(f'Non-regular destination: {name}')
    managed = names + stale_names + ['MANIFEST.txt']
    if destination.exists() and any((destination / n).exists() for n in managed):
        current = destination / 'SKILL.md'
        if not current.is_file() or not re.search(
                r'(?m)^name: ["\x27]?second-take["\x27]?\s*$', current.read_text(encoding='utf-8').split('\n---', 1)[0]):
            raise ValueError('Destination contains unrelated files. Choose a fresh directory.')
    _install(source, destination, names, stale_names)
    return names


def _install(source, destination, names, stale):
    """Verify staged bytes before replacing anything. Roll back ordinary IO errors."""
    destination.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix='.install-', dir=destination))
    staged, backup = work / 'next', work / 'prev'
    restore = []
    keep_backup = False
    try:
        for name in names:
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / name, target)
            if target.read_bytes() != (source / name).read_bytes():
                raise ValueError(f'Copy verification failed: {name}')
        (staged / 'MANIFEST.txt').write_text(
            '\n'.join(sorted(names + ['MANIFEST.txt'])) + '\n', encoding='utf-8')
        for name in names + stale + ['MANIFEST.txt']:
            target, old = destination / name, backup / name
            if target.exists():
                old.parent.mkdir(parents=True, exist_ok=True)
                os.replace(target, old)
                restore.append((target, old))
            elif name not in stale:
                target.parent.mkdir(parents=True, exist_ok=True)
                restore.append((target, None))
            if name not in stale:
                os.replace(staged / name, target)
    except BaseException:
        for target, old in reversed(restore):
            try:
                if old is not None:
                    os.replace(old, target)
                elif target.exists():
                    target.unlink()
            except OSError:
                keep_backup = True
        if keep_backup:
            print(f'Incomplete rollback. Recover original files from {backup}', file=sys.stderr)
        raise
    finally:
        if not keep_backup:
            shutil.rmtree(work, ignore_errors=True)


def extract_public(archive, destination):
    """Read reviewed regular files only, from the root or a single wrapper folder."""
    destination = Path(destination)
    if destination.exists() or destination.is_symlink():
        raise ValueError('Extraction requires a fresh directory')
    allowed = {line.strip() for line in MANIFEST.read_text(encoding='utf-8').splitlines()
               if line.strip() and not line.startswith('#')}
    is_zip = zipfile.is_zipfile(archive)
    with (zipfile.ZipFile(archive) if is_zip else tarfile.open(archive, 'r:gz')) as bundle:
        members = bundle.infolist() if is_zip else bundle
        files = {}
        roots = set()
        budget = 32 * 1024 * 1024
        for i, item in enumerate(members):
            if i >= 4096:
                raise ValueError('Too many archive entries')
            key = item.filename if is_zip else item.name
            rel = PurePosixPath(key)
            if rel.is_absolute() or '..' in rel.parts or '\\' in key:
                raise ValueError('Invalid archive path')
            directory = item.is_dir() if is_zip else item.isdir()
            if directory:
                continue
            if is_zip:
                kind = stat.S_IFMT(item.external_attr >> 16)
                regular = kind in (0, stat.S_IFREG)
            else:
                regular = item.isfile()
            if not regular or rel in files:
                raise ValueError('Non-regular or duplicate archive entry')
            if rel.name == 'SKILL.md' and len(rel.parts) <= 2:
                roots.add(rel.parent)
            files[rel] = item
        if len(roots) != 1:
            raise ValueError('Expected exactly one skill root')
        root = roots.pop()
        destination.mkdir()
        for name in sorted(allowed):
            item = files.get(root / name)
            if item is None:
                continue  # public_paths checks legacy versions and required files
            size = item.file_size if is_zip else item.size
            if not 0 <= size <= budget:
                raise ValueError('Archive exceeds size limit')
            budget -= size
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            with (bundle.open(item) if is_zip else bundle.extractfile(item)) as stream:
                data = stream.read(size + 1)
            if len(data) != size:
                raise ValueError('Archive size mismatch')
            with target.open('xb') as out:
                out.write(data)
            if name.endswith('.sh'):
                target.chmod(0o755)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path, nargs='?')
    parser.add_argument('--allow-legacy', action='store_true', help='Tolerate files introduced after the source version (see INTRODUCED); core files must still exist')
    parser.add_argument('--extract', action='store_true', help='Stage reviewed files from a ZIP or tar.gz')
    args = parser.parse_args()
    try:
        if args.extract:
            if args.destination is None or args.allow_legacy:
                parser.error('--extract requires archive and destination only')
            extract_public(args.source, args.destination)
            return
        names = copy_public(args.source, args.destination, allow_legacy=args.allow_legacy) if args.destination else public_paths(args.source, allow_legacy=args.allow_legacy)
    except (ValueError, OSError, EOFError, tarfile.TarError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.exit(1, f'Public-file check failed: {exc}\n')
    print(f'Public-file check passed: {len(names)} files')


if __name__ == '__main__':
    main()
