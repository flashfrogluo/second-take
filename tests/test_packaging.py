"""Public-boundary regressions using synthetic data only."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile
import uuid
import os
import re
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.search(r'^  version: "([^\"]+)"', (ROOT / 'SKILL.md').read_text(), re.M)[1]
FUTURE_VERSION = '.'.join([*VERSION.split('.')[:2], str(int(VERSION.split('.')[2]) + 1)])
spec = importlib.util.spec_from_file_location('package_files', ROOT / 'scripts/package_files.py')
pkg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pkg)

class PackagingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.src = self.base / 'source'
        self.dst = self.base / 'destination'
        self.src.mkdir()
        self.marker = ('private-fixture-' + uuid.uuid4().hex).encode()
        for name in pkg.public_paths(ROOT):
            target = self.src / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)

    def test_new_release_paths_fail_before_copy(self):
        with (self.src / "scripts/public-files.txt").open("a") as out:
            out.write("\nfuture-module.md\n")
        with self.assertRaisesRegex(ValueError, "matching source"):
            pkg.copy_public(self.src, self.dst, allow_legacy=True)
        self.assertFalse(self.dst.exists())

    def test_174_install_without_new_files(self):
        p = self.src / "SKILL.md"
        p.write_text(p.read_text().replace(f'version: "{VERSION}"', 'version: "1.7.4"'))
        old = self.src / "scripts/public-files.txt"
        missing = {"SKILL.en.md", "scripts/fetch_share.py"}
        for name in missing:
            (self.src / name).unlink()
        old.write_text("\n".join(s for s in old.read_text().splitlines() if s not in missing))
        pkg.copy_public(self.src, self.dst, allow_legacy=True)
        self.assertTrue((self.dst / "SKILL.md").is_file())

    def test_share_inputs_offline(self):
        spec = importlib.util.spec_from_file_location("share", ROOT / "scripts/fetch_share.py")
        share = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(share)
        for msg in (None, [], [{}], [None], [{"fragments": [None]}]):
            with self.subTest(msg=msg), self.assertRaises(SystemExit):
                share.render({"data":{"biz_data":{"messages":msg}}})
        self.assertEqual(share.parse_share_id("https://chat.deepseek.com/share/abc?x=1"), "abc")
        with self.assertRaises(SystemExit):
            share.parse_share_id("https://example.org/share/abc")
        body = [{"fragments":[{"type":"RESPONSE","content":"hello"}]}]
        self.assertIn("hello", share.render({"data":{"biz_data":{"messages":body}}}))

    def test_share_requires_source_before_opening(self):
        spec = importlib.util.spec_from_file_location("share", ROOT / "scripts/fetch_share.py")
        share = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(share)
        with mock.patch.object(share.urllib.request, "build_opener") as make:
            for argv in (["unknown_ID"], ["https://example.org/share/a"],
                         ["--deepseek-id", "https://example.org/share/a"]):
                with self.subTest(argv=argv), mock.patch.object(share.sys, "argv", ["share", *argv]), self.assertRaises(SystemExit):
                    share.main()
            make.assert_not_called()
            opener = make.return_value
            response = opener.open.return_value.__enter__.return_value
            response.read.return_value = b'{"data":{"biz_data":{"messages":[{"fragments":[{"content":"ok"}]}]}}}'
            for argv in (["--deepseek-id", "a"], ["https://chat.deepseek.com/share/a?unused=b"]):
                with mock.patch.object(share.sys, "argv", ["share", *argv]), mock.patch.object(share.sys, "stdout"):
                    share.main()
                self.assertEqual(opener.open.call_args.args[0].full_url, share.ENDPOINT + "?share_id=a")
            self.assertEqual(opener.open.call_count, 2)

    def test_unrelated_destination_is_not_adopted(self):
        self.dst.mkdir()
        readme = self.dst / 'README.md'
        readme.write_text('mine')
        with self.assertRaisesRegex(ValueError, 'unrelated'):
            pkg.copy_public(self.src, self.dst)
        self.assertEqual(readme.read_text(), 'mine')

    def test_install_io_errors_preserve_all_previous_files(self):
        names = pkg.copy_public(self.src, self.dst)
        for name in names[:2]:
            (self.dst / name).write_text('old content')
        def snapshot():
            return {p.relative_to(self.dst): p.read_bytes() for p in self.dst.rglob('*') if p.is_file()}
        previous = snapshot()
        for module, op in [(pkg.shutil, 'copy2'), (pkg.os, 'replace')]:
            real = getattr(module, op)
            def broken(src, dst):
                if Path(src).name == Path(names[1]).name and 'prev' not in Path(src).parts:
                    raise OSError('simulated disk error')
                return real(src, dst)
            with self.subTest(op=op), mock.patch.object(module, op, broken):
                with self.assertRaises(OSError):
                    pkg.copy_public(self.src, self.dst)
            self.assertEqual(snapshot(), previous)

    def test_archive_rejects_ambiguous_roots(self):
        archive = self.base / 'test.zip'
        with zipfile.ZipFile(archive, 'w') as z:
            for prefix in ['a/', 'b/']:
                z.write(self.src / 'SKILL.md', prefix + 'SKILL.md')
        with self.assertRaisesRegex(ValueError, 'one skill root'):
            pkg.extract_public(archive, self.dst)
        self.assertFalse(self.dst.exists())

    def test_share_export_is_private_and_exclusive(self):
        spec = importlib.util.spec_from_file_location("share", ROOT / "scripts/fetch_share.py")
        share = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(share)
        body = [{"fragments":[{"type":"RESPONSE","content":"test\x1b[1m"}]}]
        data = {"data":{"biz_data":{"messages":body}}}
        out = self.base / "private.txt"
        with mock.patch.object(share, "fetch", return_value=data), mock.patch.object(
                share.sys, "argv", ["share", "--deepseek-id", "fixture", "--out", str(out)]), mock.patch.object(share.sys, "stderr"):
            share.main()
            self.assertEqual(out.stat().st_mode & 0o077, 0)
            self.assertNotIn("\x1b", out.read_text())
            out.write_text('previous')
            with self.assertRaises(SystemExit):
                share.main()
            self.assertEqual(out.read_text(), 'previous')

    def poison(self):
        for name in ['.env', 'corpus/raw.txt', 'cases/private.md', 'DEVLOG.md',
                     'metrics/latest.md', 'references/nested/private.log',
                     'scripts/unknown.txt', 'backup-copy/private.md']:
            p = self.src / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(self.marker)

    def test_copy_excludes_unknown_nested_and_private_files(self):
        self.poison()
        pkg.copy_public(self.src, self.dst)
        actual = {str(p.relative_to(self.dst)) for p in self.dst.rglob('*') if p.is_file()}
        self.assertEqual(actual, set(pkg.public_paths(ROOT)) | {'MANIFEST.txt'})
        self.assertFalse(any(self.marker in p.read_bytes() for p in self.dst.rglob('*') if p.is_file()))

    def test_install_and_release_exclude_private_files(self):
        self.poison()
        subprocess.run(['bash', str(self.src / 'install.sh'), '--from-local', str(self.dst)], check=True, capture_output=True)
        self.assertFalse((self.dst / 'DEVLOG.md').exists())
        subprocess.run(['bash', str(self.src / 'scripts/release.sh'), VERSION, '--dry-run', '--repo', 'example/second-take'], check=True, capture_output=True)
        with zipfile.ZipFile(self.src / 'second-take-latest.zip') as z:
            files = {n.removeprefix('second-take/') for n in z.namelist() if not n.endswith('/')}
            self.assertEqual(files, set(pkg.public_paths(ROOT)) | {'MANIFEST.txt'})
            self.assertEqual(z.read('second-take/MANIFEST.txt').decode().splitlines(), sorted(files))
            self.assertFalse(any(self.marker in z.read(n) for n in z.namelist() if not n.endswith('/')))

    def test_remote_install_and_update_from_release(self):
        self.poison()
        subprocess.run(['bash', str(self.src / 'scripts/release.sh'), VERSION, '--dry-run', '--repo', 'example/second-take'], check=True, capture_output=True)
        # A fake downloader serves a local release, exercising extraction + copying
        # without internet or real credentials.
        bindir = self.base / 'bin'; bindir.mkdir()
        curl = bindir / 'curl'
        curl.write_text("""#!/bin/sh
api=0
for arg in "$@"; do
  case "$arg" in *api.github.com*/releases/latest) api=1;; esac
done
while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then
    if [ "$api" -eq 1 ]; then printf '{"tag_name":"v%s"}' "$TEST_VERSION" > "$2"
    else cp "$TEST_ARCHIVE" "$2"; fi
    exit 0
  fi
  shift
done
exit 1
""")

        curl.chmod(0o755)
        env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'], TEST_ARCHIVE=str(self.src / 'second-take-latest.zip'), TEST_VERSION=VERSION)
        for script in ['install.sh', 'update.sh']:
            with self.subTest(script=script):
                dest = self.base / script.replace('.sh', '-remote')
                subprocess.run(['bash', str(self.src / script), str(dest)], env=env, check=True, capture_output=True)
                self.assertEqual((dest / 'SKILL.md').read_bytes(), (self.src / 'SKILL.md').read_bytes())
                self.assertTrue((dest / 'references/思维链四标准.md').is_file())
                self.assertFalse((dest / 'corpus').exists())


    def test_missing_latest_release_never_falls_back_to_main(self):
        bindir = self.base / 'api-failure-bin'; bindir.mkdir()
        curl = bindir / 'curl'
        curl.write_text("""#!/bin/sh
printf '%s\\n' "$*" >> "$TEST_LOG"
exit 22
""")
        curl.chmod(0o755)
        log = self.base / 'network-requests.log'
        env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'], TEST_LOG=str(log))
        result = subprocess.run(['bash', str(self.src / 'update.sh'), str(self.dst)],
                                env=env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.dst.exists())
        self.assertNotIn('refs/heads/main', log.read_text())

    def test_explicit_version_rejects_wrong_archive(self):
        # A current ZIP must not be installed under a different version.
        subprocess.run(['bash', str(self.src / 'scripts/release.sh'), VERSION,
                        '--dry-run', '--repo', 'example/second-take'],
                       check=True, capture_output=True)
        bindir = self.base / 'version-bin'; bindir.mkdir()
        curl = bindir / 'curl'
        curl.write_text("""#!/bin/sh
for arg in "$@"; do
  case "$arg" in *codeload.github.com*) exit 22;; esac
done
while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then cp "$TEST_ARCHIVE" "$2"; exit 0; fi
  shift
done
exit 22
""")
        curl.chmod(0o755)
        env = dict(os.environ, PATH=str(bindir) + os.pathsep + os.environ['PATH'],
                   TEST_ARCHIVE=str(self.src / 'second-take-latest.zip'), TEST_VERSION=VERSION)
        result = subprocess.run(['bash', str(self.src / 'install.sh'),
                                 '--version', '1.7.2', str(self.dst)],
                                env=env, capture_output=True, text=True, errors='replace')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.dst.exists())
        self.assertIn('版本', result.stderr)

    def test_unpublished_version_installs_locally_without_network(self):
        skill = self.src / 'SKILL.md'
        skill.write_text(skill.read_text().replace(f'version: "{VERSION}"', f'version: "{FUTURE_VERSION}"'))
        bindir = self.base / 'offline-bin'; bindir.mkdir()
        curl = bindir / 'curl'; curl.write_text('#!/bin/sh\nexit 99\n'); curl.chmod(0o755)
        env = dict(os.environ, PATH=str(bindir)+os.pathsep+os.environ['PATH'])
        subprocess.run(['bash', str(self.src / 'install.sh'), '--from-local', str(self.dst)],
                       env=env, check=True, capture_output=True)
        self.assertIn(f'version: "{FUTURE_VERSION}"', (self.dst / 'SKILL.md').read_text())

    def test_plugin_version_mismatch_is_rejected(self):
        import json
        command = ['python3', str(self.src / 'tests/validate.py'), 'skill']
        subprocess.run(command, check=True, capture_output=True)
        for name in ['.claude-plugin/marketplace.json', '.codex-plugin/plugin.json',
                     '.cursor-plugin/plugin.json', '.antigravity-plugin/plugin.json']:
            with self.subTest(name=name):
                path = self.src / name
                original = path.read_text()
                path.write_text(original.replace(VERSION, '0.0.0'))
                result = subprocess.run(command, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stdout + result.stderr)
                path.write_text(original)

    def test_missing_file_aborts_before_write(self):
        (self.src / 'README.md').unlink()
        with self.assertRaises(ValueError): pkg.copy_public(self.src, self.dst)
        self.assertFalse(self.dst.exists())

    def test_source_symlink_rejected(self):
        p = self.src / 'README.md'
        p.unlink(); p.symlink_to(ROOT / 'README.md')
        with self.assertRaises(ValueError): pkg.copy_public(self.src, self.dst)
        self.assertFalse(self.dst.exists())

    def test_destination_symlink_rejected_before_overwrite(self):
        self.dst.mkdir()
        outside = self.base / 'outside'; outside.mkdir()
        (self.dst / 'references').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError): pkg.copy_public(self.src, self.dst)
        self.assertEqual(list(outside.iterdir()), [])
        self.assertFalse((self.dst / 'SKILL.md').exists())

    def test_destination_root_symlink_rejected_before_overwrite(self):
        outside = self.base / 'outside-root'; outside.mkdir()
        (outside / 'SKILL.md').write_text('do not overwrite')
        self.dst.symlink_to(outside, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, 'Symbolic link'):
            pkg.copy_public(self.src, self.dst)
        self.assertEqual((outside / 'SKILL.md').read_text(), 'do not overwrite')
        self.assertEqual([p.name for p in outside.iterdir()], ['SKILL.md'])

    def test_traversal_private_and_duplicate_manifest_rejected(self):
        manifest = self.base / 'list.txt'
        for entry in ['../outside', '/absolute', '.env', 'corpus/raw.txt', 'SKILL.md']:
            with self.subTest(entry=entry):
                manifest.write_text('SKILL.md\n' + entry + '\n')
                with self.assertRaises(ValueError): pkg.public_paths(self.src, manifest)

    def test_reinstall_preserves_unrecognized_local_paths(self):
        pkg.copy_public(self.src, self.dst)
        stale = self.dst / 'references' / 'old-removed-file.md'
        stale.write_text('old rule', encoding='utf-8')
        manifest = self.dst / 'MANIFEST.txt'
        manifest.write_text(manifest.read_text(encoding='utf-8') + 'references/old-removed-file.md\n', encoding='utf-8')
        pkg.copy_public(self.src, self.dst)
        self.assertEqual(stale.read_text(), 'old rule', 'a manifest entry alone cannot authorize deletion')
        self.assertTrue((self.dst / 'SKILL.md').exists())

    def test_renamed_file_leaves_no_old_copy(self):
        self.dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.src / 'SKILL.md', self.dst / 'SKILL.md')
        old = self.dst / 'tests/samples/07-video-caption.json'
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_text('{}', encoding='utf-8')
        pkg.copy_public(self.src, self.dst)
        self.assertFalse(old.exists(), 'renamed source must not leave the old name behind')
        self.assertTrue((self.dst / 'tests/samples/07-video-visual-elements.json').exists())

    def test_current_version_missing_optional_files_is_rejected(self):
        for name in pkg.INTRODUCED:
            with self.subTest(name=name):
                path = self.src / name
                data = path.read_bytes()
                path.unlink()
                with self.assertRaises(ValueError):
                    pkg.public_paths(self.src, allow_legacy=True)
                path.write_bytes(data)

    def test_stale_symlink_rejected_before_any_write(self):
        self.dst.mkdir()
        outside = self.base / 'outside'; outside.mkdir()
        victim = outside / 'victim.txt'; victim.write_text('keep')
        (self.dst / 'old-folder').symlink_to(outside, target_is_directory=True)
        (self.dst / 'MANIFEST.txt').write_text('old-folder/victim.txt\n')
        (self.dst / 'SKILL.md').write_text('original')
        with self.assertRaisesRegex(ValueError, 'Symbolic link'):
            pkg.copy_public(self.src, self.dst)
        self.assertEqual(victim.read_text(), 'keep')
        self.assertEqual((self.dst / 'SKILL.md').read_text(), 'original')

    def test_previous_manifest_symlink_and_traversal_rejected(self):
        self.dst.mkdir()
        outside = self.base / 'outside.txt'; outside.write_text('../victim.txt\n')
        manifest = self.dst / 'MANIFEST.txt'
        manifest.symlink_to(outside)
        with self.assertRaises(ValueError): pkg.copy_public(self.src, self.dst)
        manifest.unlink(); manifest.write_text('../victim.txt\n')
        with self.assertRaises(ValueError): pkg.copy_public(self.src, self.dst)
        self.assertFalse((self.dst / 'SKILL.md').exists())

    @unittest.skipUnless((ROOT / "scripts/check_repository.py").is_file(), "repository-only tool")
    def test_repository_check_rejects_unchanged_private_file(self):
        checkout = self.base / 'checkout'
        shutil.copytree(ROOT, checkout, ignore=shutil.ignore_patterns('.git', '__pycache__', 'DEVLOG.md', '*.zip'))
        subprocess.run(['git', 'init', str(checkout)], check=True, capture_output=True)
        subprocess.run(['git', '-C', str(checkout), 'add', '.'], check=True, capture_output=True)
        command = ['python3', str(checkout / 'scripts/check_repository.py')]
        subprocess.run(command, check=True, capture_output=True)
        (checkout / 'DEVLOG.md').write_text('synthetic private fixture')
        subprocess.run(['git', '-C', str(checkout), 'add', '-f', 'DEVLOG.md'], check=True, capture_output=True)
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('DEVLOG.md', result.stderr)

    @unittest.skipUnless((ROOT / "scripts/sync-local.sh").is_file(), "repository-only tool")
    def test_sync_preserves_private_files_and_stops_on_backup_failure(self):
        import tarfile
        archive = self.base / 'source.tar.gz'
        self.poison()
        with tarfile.open(archive, 'w:gz') as tar:
            tar.add(self.src, arcname='second-take')
        bindir = self.base / 'sync-bin'; bindir.mkdir()
        curl = bindir / 'curl'
        curl.write_text('#!/bin/sh\nwhile [ "$#" -gt 0 ]; do\nif [ "$1" = "-o" ]; then /bin/cp "$TEST_ARCHIVE" "$2"; exit; fi\nshift\ndone\nexit 1\n')
        curl.chmod(0o755)
        env = dict(os.environ, PATH=str(bindir)+os.pathsep+os.environ['PATH'], TEST_ARCHIVE=str(archive), DEST=str(self.dst))
        self.dst.mkdir(); (self.dst / 'references').mkdir()
        note = self.dst / 'references/local-note.md'; note.write_text('local note')
        log = self.dst / 'DEVLOG.md'; log.write_text('local log')
        skill = self.dst / 'SKILL.md'; skill.write_text('---\nname: second-take\n---\noriginal')
        command = ['bash', str(ROOT / 'scripts/sync-local.sh')]
        # Failed backup must leave the installation unchanged.
        cp = bindir / 'cp'; cp.write_text('#!/bin/sh\nexit 1\n'); cp.chmod(0o755)
        result = subprocess.run(command, env=env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(skill.read_text().endswith('original'))
        cp.unlink()
        subprocess.run(command, env=env, check=True, capture_output=True)
        self.assertEqual(note.read_text(), 'local note')
        self.assertEqual(log.read_text(), 'local log')
        self.assertEqual(skill.read_bytes(), (self.src / 'SKILL.md').read_bytes())
        self.assertFalse((self.dst / 'corpus').exists())

    def test_legacy_skips_files_introduced_after_source_version(self):
        p = self.src / 'SKILL.md'
        p.write_text(p.read_text().replace(f'version: "{VERSION}"', 'version: "1.7.1"'))
        for name, introduced in pkg.INTRODUCED.items():
            if introduced > (1, 7, 1) and (self.src / name).exists():
                (self.src / name).unlink()
        pkg.copy_public(self.src, self.dst, allow_legacy=True)
        self.assertTrue((self.dst / 'SKILL.md').exists())
        (self.src / 'README.md').unlink()
        with self.assertRaises(ValueError): pkg.public_paths(self.src, allow_legacy=True)


    @unittest.skipUnless((ROOT / "scripts/patch_readme.py").is_file(), "repository-only tool")
    def test_readme_maintenance_never_exposes_download_badge(self):
        root = self.base / 'readme-maintenance'
        root.mkdir()
        obsolete = '[![skills.sh](https://img.shields.io/badge/skills.sh-indexed-brightgreen)](https://skills.sh)'
        old_download = '[![Downloads](https://img.shields.io/github/downloads/flashfrogluo/second-take/total?style=flat&logo=github)](https://github.com/flashfrogluo/second-take/releases)'
        for name in ('README.md', 'README_EN.md'):
            (root / name).write_text(obsolete + '\n' + old_download + '\n' +
                '```bash\nnpx skills add flashfrogluo/second-take\n```\n', encoding='utf-8')
        cmd = ['python3', str(ROOT / 'scripts/patch_readme.py'), str(root)]
        subprocess.run(cmd, check=True, capture_output=True)
        once = [(root / name).read_text(encoding='utf-8') for name in ('README.md', 'README_EN.md')]
        self.assertTrue(all('github/downloads' not in body and 'Last commit' in body for body in once))
        subprocess.run(cmd, check=True, capture_output=True)
        self.assertEqual(once, [(root / name).read_text(encoding='utf-8') for name in ('README.md', 'README_EN.md')])


    @unittest.skipUnless((ROOT / "scripts/patch_readme.py").is_file(), "repository-only tool")
    def test_readme_download_badge_at_end_of_file(self):
        root = self.base / 'readme-eof'; root.mkdir()
        body = '[![Downloads](https://img.shields.io/github/downloads/flashfrogluo/second-take/total?style=flat)](https://github.com/flashfrogluo/second-take/releases)'
        p = root / 'README.md'; p.write_text(body)
        subprocess.run(['python3', str(ROOT / 'scripts/patch_readme.py'), str(root)], check=True, capture_output=True)
        self.assertEqual(p.read_text(), '')

    def test_release_transaction_with_mock_api(self):
        # Synthetic API/git fixtures; these tests do not contact GitHub.
        import json
        bindir = self.base / 'release-bin'; bindir.mkdir()
        fake = r"""#!/usr/bin/env python3
import sys,os,json
from pathlib import Path
a=sys.argv[1:]; scenario=os.environ['RELEASE_CASE']; tag='v'+os.environ['TEST_VERSION']
if Path(sys.argv[0]).name == 'git':
    if a[:2]==['rev-parse','--is-inside-work-tree']: print('true')
    elif a==['rev-parse','HEAD']: print('a'*40)
    elif a[:2]==['ls-remote','origin']: print('a'*40+'\tHEAD')
    elif a[:2]==['ls-remote','--tags'] and scenario=='existing-tag': print('a'*40+'\trefs/tags/'+tag)
    sys.exit(0)
method=a[a.index('-X')+1]
with open(os.environ['RELEASE_LOG'],'a') as f:f.write(method+'\n')
if method=='DELETE': sys.exit(0)
if method=='PATCH':
    if scenario=='publish-timeout': sys.exit(28)
    print(json.dumps({'draft':False,'tag_name':tag,'html_url':'https://github.com/example/second-take/releases/tag/'+tag}));sys.exit(0)
if '--data-binary' in a:
    if scenario=='upload-failure': sys.exit(22)
    size=Path(a[a.index('--data-binary')+1][1:]).stat().st_size
    print(json.dumps({'name':'second-take-latest.zip','state':'uploaded','size':size+(1 if scenario=='wrong-size' else 0),'browser_download_url':'https://github.com/example/asset'}))
else:
    data=json.loads(a[a.index('-d')+1]); assert data['draft'] is True and data['target_commitish']=='a'*40
    print(json.dumps({'id':123,'draft':True,'upload_url':'https://example.org' if scenario=='wrong-host' else 'https://uploads.github.com/repos/example/second-take/releases/123/assets{?name}'}))
"""
        for name in ('curl', 'git'):
            p = bindir / name; p.write_text(fake); p.chmod(0o755)
        cases = {
            'success': (0, ['POST', 'POST', 'PATCH']),
            'upload-failure': (1, ['POST', 'POST', 'DELETE']),
            'wrong-host': (1, ['POST', 'DELETE']),
            'wrong-size': (1, ['POST', 'POST', 'DELETE']),
            'publish-timeout': (1, ['POST', 'POST', 'PATCH']),
            'existing-tag': (1, []),
        }
        for case, (failure, expected) in cases.items():
            with self.subTest(case=case):
                log = self.base / (case + '.txt')
                env = dict(os.environ, PATH=str(bindir)+os.pathsep+os.environ['PATH'], GITHUB_TOKEN='synthetic-test-token', RELEASE_CASE=case, PYTHONOPTIMIZE='1', RELEASE_LOG=str(log), TEST_VERSION=VERSION)
                result = subprocess.run(['bash', str(self.src/'scripts/release.sh'), VERSION, '--repo', 'example/second-take'], env=env, capture_output=True, text=True)
                self.assertEqual(int(result.returncode != 0), failure, result.stderr)
                self.assertEqual(log.read_text().splitlines() if log.exists() else [], expected)
                self.assertNotIn('synthetic-test-token', result.stdout+result.stderr)
                if case=='publish-timeout': self.assertIn('uncertain', result.stderr)

if __name__ == '__main__': unittest.main()
