import unittest

from a2l_hex_calibrator import A2L, FormatError
from tests.fixtures import description


class LayoutDuplicates(unittest.TestCase):
    def test_equivalent_methods_with_ambiguous_unit(self):
        defs = ('/begin COMPU_METHOD M "" IDENTICAL "%1.0" "" /end COMPU_METHOD\n'
                '/begin COMPU_METHOD M "" RAT_FUNC "%1.0" "A" COEFFS 0 1 0 0 0 1 /end COMPU_METHOD')
        p = A2L(description(method="M", defs=defs)).parameters[0]
        self.assertFalse(p.problem)
        self.assertEqual(p.conversion.unit, "?")
        p = A2L(description(method="M", defs=defs.replace("0 1 0 0 0 1", "0 2 0 0 0 1"))).parameters[0]
        self.assertIn("COMPU_METHOD", p.problem)

    def test_duplicate_objects(self):
        text = description()
        block = text[text.index("/begin CHARACTERISTIC"):text.index("/end CHARACTERISTIC") + len("/end CHARACTERISTIC")]
        self.assertEqual(len(A2L(text.replace(block, block + "\n" + block)).parameters), 1)
        with self.assertRaises(FormatError):
            A2L(text.replace(block, block + "\n" + block.replace("0x80000000", "0x80000004")))

    def test_identical_layouts(self):
        block = "/begin RECORD_LAYOUT Layout /* copy */ FNC_VALUES 1 FLOAT32_IEEE\n COLUMN_DIR DIRECT /end RECORD_LAYOUT"
        self.assertEqual(len(A2L(description(defs=(block + "\n") * 2)).parameters), 1)

    def test_conflicting_layouts(self):
        block = "/begin RECORD_LAYOUT Layout FNC_VALUES 1 UBYTE COLUMN_DIR DIRECT /end RECORD_LAYOUT"
        with self.assertRaisesRegex(FormatError, "RECORD_LAYOUT.*Layout"):
            A2L(description(defs=block))
