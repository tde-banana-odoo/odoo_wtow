# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'WToW GL',
    'version': '1.0',
    'category': 'WTOW',
    'complexity': 'easy',
    'description': """Grunka Lunka Army Builder Data""",
    'depends': [
        'mail',
        'wtow_armies',
    ],
    'data': [
        'faction_data/wtow_faction.xml',
        # content
        'faction_data/wtow_rule.xml',  # required for equipment
        'faction_data/wtow_equipment.xml',
        # profiles
        'faction_data/wtow_profile_cha.xml',
        'faction_data/wtow_profile_mount.xml',
        'faction_data/wtow_profile_inf.xml',
        'faction_data/wtow_profile_cav.xml',
        # units
        'unit_data/wtow_unit_cha.xml',
        'unit_data/wtow_unit_inf.xml',
        'unit_data/wtow_unit_cav.xml',
        # composition rules
        'faction_data/wtow_faction_rule.xml',
    ],
    'author': "Thibault Delavallee",
    'license': 'LGPL-3',
}
