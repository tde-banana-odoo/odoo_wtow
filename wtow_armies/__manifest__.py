{
    'name': 'WToW Armies',
    'version': '1.0',
    'category': 'WTOW',
    'complexity': 'easy',
    'description': """
    """,
    'depends': [
        'mail',
        'wtow_player',
    ],
    'data': [
        'data/res_lang.xml',
        'data/wtow_source.xml',
        'data/wtow_faction.xml',
        'data/wtow_rule.xml',  # needed for equipment
        'data/wtow_rule_specific.xml',  # needed for equipment
        'data/wtow_rule_magic.xml',  # needed for equipment
        'data/wtow_rule_unit.xml',  # needed for categories
        'data/wtow_unit_category.xml',  # needed for equipment
        'data/wtow_magic.xml',
        'data/wtow_equipment.xml',
        'data/wtow_equipment_magic.xml',
        'data/wtow_unit_slot.xml',
        'security/ir.model.access.csv',
        'views/wtow_equipment_views.xml',
        'views/wtow_list_views.xml',
        'views/wtow_list_entry_views.xml',
        'views/wtow_list_entry_option_views.xml',
        'views/wtow_magic_views.xml',
        'views/wtow_magic_spell_views.xml',
        'views/wtow_unit_views.xml',
        'views/wtow_preset_unit_views.xml',
        'views/wtow_profile_views.xml',
        'views/wtow_rule_views.xml',
        'views/wtow_source_views.xml',
        'views/wtow_unit_category_views.xml',
        'views/wtow_unit_option_views.xml',
        'views/wtow_unit_slot_views.xml',
        'views/wtow_faction_rule_entry_views.xml',
        'views/wtow_faction_rule_views.xml',
        'views/wtow_faction_set_views.xml',
        'views/wtow_faction_views.xml',
        'views/wtow_menus.xml',
        'templates/wtow_portal_layouts.xml',
        'templates/wtow_portal_templates.xml',
    ],
    'assets': {
        'wtow_armies.portal_assets': [
        ],
        'web.assets_backend': [
            'wtow_armies/static/src/fields/entries_one2many/*',
        ],
    },
    'author': "Thibault Delavallee",
    'license': 'LGPL-3',
}
