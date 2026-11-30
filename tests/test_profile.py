import importlib.util
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('update_profile', ROOT / 'scripts' / 'update_profile.py')
profile = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(profile)


class ProfileTests(unittest.TestCase):
    def test_repository_filter_and_pagination(self):
        first = [
            {'name': 'visible', 'private': False, 'fork': False, 'archived': False, 'disabled': False, 'pushed_at': '2026-01-01'},
            {'name': 'secret', 'private': True, 'fork': False, 'archived': False, 'disabled': False},
            {'name': 'fork', 'private': False, 'fork': True, 'archived': False, 'disabled': False},
            {'name': 'hemanth-reddy18', 'private': False, 'fork': False, 'archived': False, 'disabled': False},
        ]
        first.extend({'name': f'visible-{i}', 'private': False, 'fork': False, 'archived': False, 'disabled': False} for i in range(96))
        with patch.object(profile, 'api', side_effect=[first, []]) as request:
            result = profile.repositories()
        self.assertEqual(len(result), 97)
        self.assertEqual(request.call_count, 2)
        self.assertIn('page=2', request.call_args.args[0])

    def test_project_rows_include_real_metadata_and_escape_text(self):
        result = profile.project_table([{
            'name': 'site <one>', 'description': 'A | useful project', 'language': 'Python',
            'homepage': 'https://example.com', 'stargazers_count': 3, 'pushed_at': '2026-02-03T00:00:00Z'
        }])
        self.assertIn('[site &lt;one&gt;]', result)
        self.assertIn('[site](https://example.com)', result)
        self.assertIn('| 3 | 2026-02-03 |', result)
        self.assertNotIn('A | useful project', result)

    def test_api_failure_preserves_generated_readme_and_assets(self):
        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            readme = temp_root / 'README.md'
            assets = temp_root / 'profile-assets'
            assets.mkdir()
            readme.write_text('prefix\n<!-- PROJECTS:START -->\nold catalogue\n<!-- PROJECTS:END -->\n', encoding='utf-8')
            asset = assets / 'keep.svg'
            asset.write_text('keep', encoding='utf-8')
            with patch.object(profile, 'ROOT', temp_root), patch.object(profile, 'ASSETS', assets), patch.object(profile, 'repositories', side_effect=RuntimeError('network unavailable')):
                with self.assertRaisesRegex(RuntimeError, 'network unavailable'):
                    profile.refresh()
            self.assertIn('old catalogue', readme.read_text(encoding='utf-8'))
            self.assertEqual(asset.read_text(encoding='utf-8'), 'keep')

    def test_all_svg_assets_parse_and_readme_references_exist(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        for svg_path in (ROOT / 'profile-assets').glob('*.svg'):
            ET.parse(svg_path)
            if not svg_path.stem.endswith('-light') and not svg_path.stem.startswith('header-'):
                self.assertIn(svg_path.name, readme)
        self.assertIn('hero-blank-dark.svg', readme)

    def test_clock_uses_kolkata_timezone_and_resynchronizes_to_second_boundaries(self):
        html = (ROOT / 'docs' / 'index.html').read_text(encoding='utf-8')
        js = (ROOT / 'docs' / 'app.js').read_text(encoding='utf-8')
        css = (ROOT / 'docs' / 'styles.css').read_text(encoding='utf-8')
        self.assertIn('styles.css', html)
        self.assertIn('app.js', html)
        self.assertIn('menubar-clock', html)
        self.assertIn('Asia/Kolkata', js)
        self.assertIn('Date.now() % 1000', js)
        self.assertIn('window.setTimeout(render, delay)', js)
        self.assertNotIn('setInterval', js)
        for event in ('visibilitychange', 'pageshow', 'focus', 'online'):
            self.assertIn(event, js)
        self.assertIn('digit-arrive', css)
        self.assertIn('--bg: #05070b', css)
        self.assertNotIn('prefers-color-scheme: light', css)

    def test_readme_has_no_clock_readout_and_keeps_live_clock_icon(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8').lower()
        self.assertNotIn('snapshot', readme)
        self.assertNotIn('hh:mm:ss', readme)
        self.assertIn('hemanth-reddy18.github.io/hemanth-reddy18/', readme)
        self.assertNotIn('projects](#projects) · [live clock', readme)
        self.assertIn('alt="live ist clock"', readme)

    def test_premium_header_keeps_right_side_blank_without_time_panel(self):
        header = profile.header('dark')
        expertise = profile.expertise('dark')
        root = ET.fromstring(header)
        ET.fromstring(expertise)
        self.assertIn('Hemanth Reddy', header)
        self.assertIn('On-device AI', header)
        self.assertIn('BENGALURU, INDIA', header)
        self.assertNotIn('SNAPSHOT', header)
        self.assertNotIn('BENGALURU  /  IST', header)
        self.assertNotIn('OPEN LIVE CLOCK', header)
        self.assertTrue(all(int(node.get('x', '0')) < 585 for node in root.findall('{http://www.w3.org/2000/svg}text')))
        for title in ('On-device AI', 'Product Design', 'AI Engineer'):
            self.assertIn(title, expertise)
        self.assertIn('#05070B', header)


if __name__ == '__main__':
    unittest.main()
