import unittest

from a2l_hex_calibrator import A2L, FormatError
from tests.fixtures import description


class LayoutDuplicates(unittest.TestCase):
    def test_identical_layouts(self):
        block = "/begin RECORD_LAYOUT Layout /* copy */ FNC_VALUES 1 FLOAT32_IEEE\n COLUMN_DIR DIRECT /end RECORD_LAYOUT"
        self.assertEqual(len(A2L(description(defs=(block + "\n") * 2)).parameters), 1)

    def test_conflicting_layouts(self):
        block = "/begin RECORD_LAYOUT Layout FNC_VALUES 1 UBYTE COLUMN_DIR DIRECT /end RECORD_LAYOUT"
        with self.assertRaisesRegex(FormatError, "RECORD_LAYOUT.*Layout"):
            A2L(description(defs=block))
