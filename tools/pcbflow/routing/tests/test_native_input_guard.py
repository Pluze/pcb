"""Malformed boards must never reach the native KiCad worker."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from freerouting_candidate import validate_native_input, worker, inset_rectangular_boundary


class NativeInputGuardTests(unittest.TestCase):
    def test_parentheses_inside_quoted_net_are_valid(self):
        validate_native_input('(kicad_pcb (net "Net-(J2-Pin_2)"))')

    def test_malformed_net_is_rejected_before_native_import(self):
        with tempfile.TemporaryDirectory() as directory:
            board = Path(directory) / 'bad.kicad_pcb'
            board.write_text('(kicad_pcb (net "Net-(J2-Pin_2))')
            with mock.patch('builtins.__import__', side_effect=AssertionError('native import reached')):
                with self.assertRaisesRegex(ValueError, 'invalid PCB'):
                    worker('export', board, board.with_suffix('.dsn'))

    def test_truncated_extra_and_unbalanced_roots_fail(self):
        for text in ['(kicad_pcb', '(kicad_pcb))', '(kicad_pcb)(extra)', '(wrong_root)', '(kicad_pcb) junk']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                validate_native_input(text)


class BoundaryMarginTests(unittest.TestCase):
    def test_inset_preserves_rectangle_winding_and_source_units(self):
        source = '(pcb (boundary (path pcb 0 43000 -36800 26000 -36800 26000 -20600 43000 -20600 43000 -36800)))'
        result = inset_rectangular_boundary(source, 0.25)
        self.assertIn('42750 -36550 26250 -36550 26250 -20850 42750 -20850 42750 -36550', result)
        self.assertEqual(inset_rectangular_boundary(source, 0), source)

    def test_nonrectangular_boundary_fails_closed(self):
        with self.assertRaises(ValueError):
            inset_rectangular_boundary('(pcb (boundary (path pcb 0 0 0 1 0 1 1 0 0)))', 0.25)
