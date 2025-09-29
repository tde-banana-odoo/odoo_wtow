# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'WToW DoW',
    'version': '1.0',
    'category': 'WTOW',
    'complexity': 'easy',
    'description': """Dogs of War Army Builder Data""",
    'depends': [
        'wtow_armies',
    ],
    'data': [
        'faction_data/wtow_faction.xml',
        'faction_data/wtow_rule.xml',  # required for equipment
        'faction_data/wtow_rule_cha.xml',  # required for profiles
        'faction_data/wtow_equipment.xml',
        # profiles
        'unit_data/wtow_profile_inf_ror.xml',
        # units
        'unit_data/wtow_unit_inf_ror.xml',
        # composition
        'faction_data/wtow_faction_rule_ga.xml',
        # presets
        # data lists
    ],
    'author': "Thibault Delavallee",
    'license': 'LGPL-3',
}
