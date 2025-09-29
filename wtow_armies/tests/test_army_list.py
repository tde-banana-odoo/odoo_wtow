from odoo.addons.wtow_armies.tests.common import WTowCase
from odoo.tests import tagged


@tagged('wtow_army_list')
class TestArmyList(WTowCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        cls.test_army_list = cls.env['wtow.list'].create([
            {
                'army_id': cls.test_army.id,
                'entry_ids': [
                    (0, 0, {
                        'unit_id': cls.test_army_units[0].id,
                        'unit_count': 20,
                        'option_ids': [],
                    }),
                    (0, 0, {
                        'unit_id': cls.test_army_units[1].id,
                        'unit_count': 20,
                        'option_ids': [
                            (5, 0),
                            (4, cls.test_army_units[1].option_ids[0].id),
                        ],
                    }),
                ],
                'name': 'Test List',
            },
        ])

    def test_army_list_cost(self):
        """ Test cost computation """
        army_list = self.test_army_list.with_env(self.env)
        self.assertEqual(army_list.cost, 500)
