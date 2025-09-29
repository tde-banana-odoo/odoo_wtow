# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'WToW Wood Elves',
    'version': '1.0',
    'category': 'WTOW',
    'complexity': 'easy',
    'description': """Wood Elves Army Builder Data""",
    'depends': [
        'mail',
        'wtow_armies',
    ],
    'data': [
        # profiles
        'faction_data/wtow_rule.xml',  # required for equipment
        # profiles
        'unit_data/wtow_profile_cha.xml',
        'unit_data/wtow_profile_mount.xml',  # required for cavalry
        'unit_data/wtow_profile_inf.xml',
        'unit_data/wtow_profile_cav.xml',
        'unit_data/wtow_unit_cha.xml',
        'unit_data/wtow_unit_inf.xml',
        'unit_data/wtow_unit_cav.xml',
        # composition
        'faction_data/wtow_faction.xml',
        'faction_data/wtow_faction_rule_ga.xml',
    ],
    'author': "Thibault Delavallee",
    'license': 'LGPL-3',
}
