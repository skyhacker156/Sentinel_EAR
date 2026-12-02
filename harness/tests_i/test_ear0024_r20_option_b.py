"""R20 option B (Founder decision required before this patch applies): daily loss stop = min($15, 3% of equity)."""
import unittest
from fractions import Fraction as F
from test_i4_execution import ASSET
from sl_pt_001i.lifecycle import freeze_policy_from_account


class R20OptionB(unittest.TestCase):
    def test_ceiling(self):
        for eq, want in (("500", "15"), ("3000", "15"), ("400", "12"), ("100", "3")):
            self.assertEqual(freeze_policy_from_account(eq, eq, ASSET).daily_loss_stop, F(want), eq)


if __name__ == "__main__":
    unittest.main()
