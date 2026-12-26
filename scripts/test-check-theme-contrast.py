import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('theme',Path(__file__).with_name('check-theme-contrast.py'))
theme=importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)

OLD=':root{--light:#faf8f8;--highlight:#8f9fa926;--dark:#2b2b2b;--darkgray:#4e4e4e;--gray:#727272;--secondary:#284b63;--tertiary:#587971}:root[saved-theme=dark]{--light:#161618;--highlight:#8f9fa926;--dark:#ebebec;--darkgray:#d4d4d4;--gray:#7f7f7f;--secondary:#7b97aa;--tertiary:#84a59d}'
NEW=OLD.replace('#727272','#626262').replace('#587971','#476960').replace('#7f7f7f','#9b9b9b').replace('#7b97aa','#89a6b8')

class PaletteTests(unittest.TestCase):
    def test_reference_black_white(self):
        self.assertAlmostEqual(theme.ratio(theme.parse_rgb('#000000'),theme.parse_rgb('#ffffff')),21.)
    def test_tint_composite(self):
        result=theme.composite(theme.parse_rgb('#8f9fa926'),theme.parse_rgb('#faf8f8'))
        self.assertAlmostEqual(theme.ratio(theme.parse_rgb('#587971'),result),4.0028,places=3)
    def test_regression_detects_original_pairs(self):
        pairs, failures=theme.inspect(OLD)
        self.assertEqual(len(pairs),20)
        self.assertEqual({x[:3] for x in failures},{('light','tinted','gray'),('light','tinted','tertiary'),('dark','tinted','gray')})
    def test_candidate_passes_all_pairs(self):
        pairs,failures=theme.inspect(NEW)
        self.assertEqual(len(pairs),20)
        self.assertEqual(failures,[])
    def test_missing_palette_is_failure(self):
        with self.assertRaises(ValueError):
            theme.inspect(':root{--light:#faf8f8}')
if __name__=='__main__':unittest.main()
