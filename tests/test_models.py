"""models/ holds the baked compiled std28 model and its include, and nothing else; the include
must carry no confidential card value. The transistor model cards are confidential: their values
are compiled into std28_bsimimg.osdi as raw (non-text) doubles, and std28_models.inc only
references the compiled models, so neither exposes a card value as text. These checks guard that
the include stays a pure model-reference file and models/ stays minimal (resume-plan step 8)."""
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MODELS = ROOT / 'models'
EXPECTED = {'std28_bsimimg.osdi', 'std28_models.inc'}
# A compiled-model reference: .model <device> std28_bsimimg STD28DEV=<index>
MODEL_LINE = re.compile(r'^\.model\s+\w+\s+std28_bsimimg\s+STD28DEV=\d+\s*$')
# Card values are floating-point (decimal or scientific); the include must contain none.
FLOAT = re.compile(r'\d+\.\d+|\d+[eE][+-]?\d+')


class ModelsTest(unittest.TestCase):

    def test_models_dir_holds_exactly_the_expected_files(self):
        self.assertTrue(MODELS.is_dir(), 'models/ is missing')
        actual = {p.name for p in MODELS.iterdir() if p.is_file()}
        self.assertEqual(actual, EXPECTED,
                         f'models/ holds {sorted(actual)}; expected {sorted(EXPECTED)}')

    def test_inc_holds_no_card_value(self):
        text = (MODELS / 'std28_models.inc').read_text()
        self.assertIsNone(FLOAT.search(text),
                          'std28_models.inc contains a floating-point number (possible card value)')
        for line in text.splitlines():
            s = line.strip()
            if not s or s.startswith('*'):   # blank or SPICE comment
                continue
            self.assertIsNotNone(MODEL_LINE.match(s),
                                 f'unexpected non-reference line in std28_models.inc: {line!r}')


if __name__ == '__main__':
    unittest.main()