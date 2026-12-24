import os
import unittest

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


if __name__ == '__main__':
    unittest.main()
