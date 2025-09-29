# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'WToW OG',
    'version': '1.0',
    'category': 'WTOW',
    'complexity': 'easy',
    'description': """Orcs and Goblins Tribes Army Builder Data""",
    'depends': [
        'mail',
        'wtow_armies',
    ],
    'data': [
        'faction_data/wtow_faction.xml',
        'faction_data/wtow_rule.xml',  # required for equipment
        'faction_data/wtow_equipment.xml',
        # profiles
        'unit_data/wtow_profile_cha.xml',
        'unit_data/wtow_profile_unit.xml',
        'unit_data/wtow_profile_mount.xml',
        'unit_data/wtow_profile_mounted.xml',
        'unit_data/wtow_profile_other.xml',
        # units
        'unit_data/wtow_unit_cha_orc.xml',
        'unit_data/wtow_unit_cha_gob.xml',
        'unit_data/wtow_unit_inf_gob.xml',
        'unit_data/wtow_unit_inf_orc.xml',
        'unit_data/wtow_unit_cav.xml',
        'unit_data/wtow_unit_chariot.xml',
        'unit_data/wtow_unit_warmachine.xml',
        'unit_data/wtow_unit_monster.xml',
        # composition
        'faction_data/wtow_faction_rule_ga.xml',
        # presets
        'preset_data/wtow_preset_unit.xml',
        # data lists
        'list_data/list_0/wtow_list.xml',
        # 'list_data/list_0/wtow_list_unit.xml',
        # 'list_data/list_1/wtow_list.xml',
        # 'list_data/list_1/wtow_list_unit.xml',
    ],
    'author': "Thibault Delavallee",
    'license': 'LGPL-3',
}
