import os
import re
import unittest
from collections import Counter

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_bytes(relpath):
    with open(os.path.join(REPO_ROOT, *relpath.split('/')), 'rb') as f:
        return f.read()


def read_text(relpath):
    with open(os.path.join(REPO_ROOT, *relpath.split('/')),
              encoding='utf-8') as f:
        return f.read()


class LineEndingHygieneTests(unittest.TestCase):
    """#506: scripts must stay LF so Linux shebangs keep working."""

    def test_gitattributes_enforces_lf_for_python_scripts(self):
        attrs = read_text('.gitattributes')
        self.assertRegex(attrs, r'(?m)^\*\.py\s+text\s+eol=lf\s*$')

    def test_setup_py_has_no_crlf(self):
        self.assertNotIn(b'\r', read_bytes('setup.py'))


class UiTextTests(unittest.TestCase):
    """#523/#567: the ISO Imager warning must spell "responsible"."""

    def test_imager_warning_typo_fixed_in_ui_and_generated_file(self):
        for relpath in ('scripts/gui/multibootusb.ui',
                        'scripts/gui/ui_multibootusb.py'):
            with self.subTest(relpath=relpath):
                content = read_text(relpath)
                self.assertNotIn('responsile', content)
                self.assertIn('responsible', content)


class DocumentationTests(unittest.TestCase):
    """#553/#477/#509/#481/#225: developer documentation is present."""

    def test_readme_documents_optional_qemu(self):
        readme = read_text('README.md')
        self.assertIn('qemu-system-x86', readme)
        self.assertRegex(readme, r'(?i)optional[^\n]*qemu|qemu[^\n]*optional')

    def test_developer_docs_exist(self):
        for relpath in ('docs/adding-distros.md', 'docs/translations.md',
                        'docs/binary-assets.md'):
            with self.subTest(relpath=relpath):
                path = os.path.join(REPO_ROOT, *relpath.split('/'))
                self.assertTrue(os.path.isfile(path), relpath)

    def test_readme_links_developer_docs(self):
        readme = read_text('README.md')
        for name in ('docs/adding-distros.md', 'docs/translations.md',
                     'docs/binary-assets.md'):
            self.assertIn(name, readme)

    def test_readme_documents_persistence_between_sessions(self):
        readme = read_text('README.md')
        for needle in ('casper-rw', 'LiveOS/overlay', 'survive reboots'):
            self.assertIn(needle, readme)


class TriageDocConsistencyTests(unittest.TestCase):
    """docs/issue-triage.md summary tables must match the listed rows."""

    STATUSES = ('本 fork 已修', '本 fork 已缓解', '待办可做',
                '需 Linux 真机或真实 U 盘', '上游特性/超范围')
    ROW_RE = re.compile(
        r'^\|\s*(\d+)\s*\|[^|]*\|\s*\d{4}\s*\|([^|]*)\|([^|]*)\|\s*$')

    @classmethod
    def setUpClass(cls):
        cls.text = read_text('docs/issue-triage.md')
        cls.lines = cls.text.splitlines()
        cls.rows = []
        section = None
        for line in cls.lines:
            m = re.match(r'^### (.+?)（\d+ 条）\s*$', line)
            if m:
                section = m.group(1).strip()
                continue
            if line.startswith('## '):
                section = None
            rm = cls.ROW_RE.match(line)
            if rm and section:
                cls.rows.append((rm.group(1), rm.group(2).strip(),
                                 rm.group(3).strip(), section))

    def test_rows_and_status_counts_match(self):
        self.assertEqual(len(self.rows), 191)
        counts = Counter(r[1] for r in self.rows)
        self.assertEqual(set(counts), set(self.STATUSES))
        for status in self.STATUSES:
            m = re.search(
                r'^\| %s \| .+? \| (\d+) \| ([\d.]+%%?) \|$' % re.escape(status),
                self.text, re.M)
            self.assertIsNotNone(m, status)
            self.assertEqual(int(m.group(1)), counts[status], status)

    def test_theme_matrix_matches_rows(self):
        themes = []
        for num, status, reason, section in self.rows:
            if section not in themes:
                themes.append(section)
        for theme in themes:
            theme_rows = [r for r in self.rows if r[3] == theme]
            c = Counter(r[1] for r in theme_rows)
            expected = [str(len(theme_rows))] + [
                str(c[s]) for s in ('本 fork 已修', '本 fork 已缓解',
                                    '待办可做', '需 Linux 真机或真实 U 盘',
                                    '上游特性/超范围')]
            m = re.search(r'^\| %s \| (.+?) \|$' % re.escape(theme),
                          self.text, re.M)
            self.assertIsNotNone(m, theme)
            self.assertEqual([x.strip() for x in m.group(1).split('|')],
                             expected, theme)

    def test_total_row_matches(self):
        counts = Counter(r[1] for r in self.rows)
        expected = '| **合计** | **%d** | %s |' % (
            len(self.rows),
            ' | '.join('**%d**' % counts[s] for s in self.STATUSES))
        self.assertIn(expected, self.text)

    def test_misfiled_and_question_issues_are_classified(self):
        status = {num: s for num, s, _reason, _section in self.rows}
        for issue in ('502', '545'):
            self.assertEqual(status[issue], '上游特性/超范围', issue)
        self.assertEqual(status['513'], '需 Linux 真机或真实 U 盘')
        self.assertEqual(status['551'], '本 fork 已缓解')
        # #356: the GUI now ships an Unmount USB button (mitigated until the
        # eject is verified on real hardware).
        self.assertEqual(status['356'], '本 fork 已缓解')


if __name__ == '__main__':
    unittest.main()
