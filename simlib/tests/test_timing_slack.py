"""Unit tests for timing_slack.py (settling slack = PER - (t mod PER)).

    vy -m unittest tests/test_timing_slack.py
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import timing_slack as ts

VCD = """\
$timescale 1ps $end
$scope module tb $end
$var reg 1 ! CP $end
$scope module dut_u $end
$var wire 1 ! CP $end
$var reg 1 " STATE $end
$var wire 1 # E $end
$upscope $end
$upscope $end
$enddefinitions $end
#0
0!
0"
x#
#50
1!
#100
0!
#150
1!
0#
#185
1#
#200
0!
1"
#285
0#
"""


class TestSlack(unittest.TestCase):
    def test_change_at_085_per(self):
        r = ts.slack([("n", 285.0)], 100.0, 100.0)
        self.assertEqual((r["min_slack_ps"], r["edge_ps"]), (15.0, 300.0))

    def test_change_on_an_edge_starts_the_new_period(self):
        r = ts.slack([("n", 200.0)], 100.0, 100.0)
        self.assertEqual((r["min_slack_ps"], r["edge_ps"]), (100.0, 300.0))

    def test_changes_before_init_are_ignored(self):
        self.assertIsNone(ts.slack([("n", 90.0)], 100.0, 100.0)["min_slack_ps"])


class TestVcd(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.vcd = Path(self.td.name) / "t.vcd"
        self.vcd.write_text(VCD)

    def tearDown(self):
        self.td.cleanup()

    def test_min_node_and_driven_clock_excluded(self):
        ev, unk = ts.vcd_events(self.vcd, 100.0, "tb.dut_u", exclude=["tb.CP"])
        self.assertNotIn("tb.dut_u.CP", {n for n, _ in ev})   # alias of the driven clock
        r = ts.slack(ev, 100.0, 100.0)
        self.assertEqual((r["min_slack_ps"], r["node"]), (15.0, "tb.dut_u.E"))
        self.assertEqual(unk, [])                                # x only at start-up

    def test_clock_counts_when_not_excluded(self):
        ev, _ = ts.vcd_events(self.vcd, 100.0, "tb.dut_u")
        self.assertIn(("tb.dut_u.CP", 150.0), ev)


if __name__ == "__main__":
    unittest.main()
