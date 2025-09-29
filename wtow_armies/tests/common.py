from odoo.tests.common import TransactionCase


class WTowCase(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.unit_category_inf = cls.env.ref('wtow_armies.wtow_unit_category_inf')
        cls.unit_category_inf_cha = cls.env.ref('wtow_armies.wtow_unit_category_inf_cha')
        cls.unit_category_cav_list = cls.env.ref('wtow_armies.wtow_unit_category_cav_light')

        cls.test_army = cls.env['wtow.army'].create([
            {
                'alignment': 'order',
                'name': 'Lapinous',
            },
        ])
        cls.test_army_profiles = cls.env['wtow.profile'].create([
            {
                'army_id': cls.test_army.id,
                'name': 'Lapinou',
                'unit_category_id': cls.unit_category_inf.id,
            },
        ])
        cls.test_army_units = cls.env['wtow.unit'].create([
            {
                'army_id': cls.test_army.id,
                'cost': 10,
                'name': 'Petits lapinous',
                'option_ids': [
                    (5, 0),
                    (0, 0, {
                        'cost': 1,
                        'option_key': 'wea_add',
                    }),
                ],
                'profile_ids': [(5, 0), (4, cls.test_army_profiles[0].id)],
            },
            {
                'army_id': cls.test_army.id,
                'cost': 14,
                'name': 'Lapinous adolescents',
                'option_ids': [
                    (5, 0),
                    (0, 0, {
                        'cost': 1,
                        'option_key': 'wea_add',
                    }),
                    (0, 0, {
                        'cost': 2,
                        'option_key': 'wea_bow_short',
                    }),
                ],
                'profile_ids': [(5, 0), (4, cls.test_army_profiles[0].id)],
            },
        ])
