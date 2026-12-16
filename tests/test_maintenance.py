"""Repository-only maintenance tests. Never touch a real host installation."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from xml.etree import ElementTree
import plistlib
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], []

    def handle_starttag(self, tag, attrs):
        for attr, val in attrs:
            if attr == 'id':
                self.ids.append(val)
            if attr in ('href', 'src') and val:
                self.links.append(val)


class MaintenanceTests(unittest.TestCase):
    def test_shell_syntax_and_plist(self):
        for script in ROOT.rglob('*.sh'):
            subprocess.run(['bash', '-n', str(script)], check=True)
        with next((ROOT / 'scripts/schedule').glob('*.plist')).open('rb') as plist:
            data = plistlib.load(plist)
        self.assertEqual(len(data['StartCalendarInterval']), 4)

    @unittest.skipUnless(shutil.which('node'), 'optional Node.js runtime')
    def test_site_theme_and_copy(self):
        subprocess.run(['node', str(ROOT / 'tests/site.mjs')], check=True)

    def test_public_site(self):
        for file in (ROOT / 'docs/assets').glob('*.svg'):
            ElementTree.parse(file)
        for file in (ROOT / 'docs').glob('index*.html'):
            doc = Document()
            doc.feed(file.read_text(encoding='utf-8'))
            self.assertEqual(len(doc.ids), len(set(doc.ids)))
            self.assertTrue({'theme', 'copy', 'cmd'} <= set(doc.ids))
            for link in doc.links:
                if link.startswith('#'):
                    self.assertIn(link[1:], doc.ids)
                elif not link.startswith(('https:', 'http:', 'mailto:')):
                    self.assertTrue((file.parent / link.split('#')[0]).exists(), link)

    def test_metrics_skip_unrelated_skill_and_handle_missing_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            curl = base / 'curl'
            curl.write_text("""#!/usr/bin/env python3
import json, sys, os
from pathlib import Path
params = sys.argv[1:]
dest = Path(params[params.index('-o')+1])
if dest.name == 'repo.json':
    data = {'stargazers_count': 50}
elif dest.name == 'skills.json':
    data = {'skills':[{'id':'sample/skill/other','installs':99},
                      {'id':'sample/skill/wanted','installs':5}]}
elif dest.name == 'releases.json' and os.environ.get('HAVE_RELEASES'):
    data = [{'tag_name':'v1','assets':[{'download_count':2,'name':'asset'}]}]
else:
    sys.exit(22)
dest.write_text(json.dumps(data))
""", encoding='utf-8')
            curl.chmod(0o755)
            env = dict(HOME=tmp, PATH=tmp + os.pathsep + os.environ['PATH'],
                       OUT_DIR=str(base / 'out'), REPO='sample/skill', SKILL_ID='sample/skill',
                       SKILL_NAME='wanted')
            command = ['bash', str(ROOT / 'scripts/stats.sh')]
            history = base / 'out/history.jsonl'
            subprocess.run(command + ['--no-write'], env=env, check=True, capture_output=True)
            self.assertFalse(history.exists())
            for available in (True, False):
                env['HAVE_RELEASES'] = '1' if available else ''
                subprocess.run(command, env=env, check=True, capture_output=True)
                row = json.loads(history.read_text(encoding='utf-8'))
                self.assertEqual(row['installs'], 5)
                self.assertEqual(row['downloads'], 2 if available else None)
            row['traffic_14d_uniques'] = 1
            history.write_text(json.dumps(row), encoding='utf-8')
            result = subprocess.run(command + ['--history'], env=env, check=True, capture_output=True)
            self.assertNotIn(b'5000.0%', result.stdout)
            history.write_text('corrupt', encoding='utf-8')
            result = subprocess.run(command, env=env, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(history.read_text(encoding='utf-8'), 'corrupt')


if __name__ == '__main__':
    unittest.main()
