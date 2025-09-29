from odoo.addons.wtow_armies.tests.common import WTowCase
from odoo.tests import tagged


@tagged('wtow_army')
class TestArmyModels(WTowCase):

    def test_army_values(self):
        """ Army model various computation """
        army = self.test_army.with_env(self.env)
        self.assertEqual(army.name, 'Lapinous')
