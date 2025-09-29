from markupsafe import Markup

from odoo import api, fields, models
from odoo.tools.translate import _


class WToWUnit(models.Model):
    _name = 'wtow.unit'
    _description = "Unit"
    _order = 'sequence asc, name asc'

    name = fields.Char(
        string="Name", translate=True,
        compute='_compute_name', readonly=False, store=True,
    )
    sequence = fields.Integer(default=10)
    # background
    description_captain = fields.Text()
    description_misc = fields.Text()
    # faction
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        required=True, ondelete="cascade", index='btree',
        compute='_compute_faction_id', readonly=False, store=True, precompute=True,
    )
    unit_category_id = fields.Many2one(
        'wtow.unit.category', string="Category",
        required=True, ondelete="cascade", index='btree',
        compute='_compute_unit_category_id', readonly=False, store=True, precompute=True,
    )
    # profiles
    profile_ids = fields.Many2many(
        'wtow.profile', compute='_compute_profile_ids', store=False,
    )
    profile_multi = fields.Boolean(compute='_compute_profile_multi')
    profile_multi_option = fields.Boolean(compute='_compute_profile_multi_option')
    profile_main_id = fields.Many2one(
        'wtow.profile', string="Main Profile", store=True,
    )
    profile_cha_ids = fields.Many2many(
        'wtow.profile', string="Character Profiles",
    )
    profile_mixed_id = fields.Many2one(
        'wtow.profile', string="Other Profile",
    )
    profile_crew_id = fields.Many2one(
        'wtow.profile', string="Crew Profile",
    )
    profile_mount_id = fields.Many2one(
        'wtow.profile', string="Mount Profile",
    )
    # main profile configuration
    min_size = fields.Integer("Minimal size", compute='_compute_sizes', readonly=False, store=True)
    max_size = fields.Integer("Maximal size", compute='_compute_sizes', readonly=False, store=True)
    size_fixed = fields.Boolean("Fixed size", compute='_compute_size_fixed')
    cost_profile_main = fields.Integer(related='profile_main_id.cost')
    cost_base_fixed = fields.Integer()  # e.g. RoR
    socle = fields.Selection(related='profile_main_id.socle')
    is_character = fields.Boolean("Character", related='profile_main_id.is_character')
    is_magician = fields.Boolean("Magician", related='profile_main_id.is_magician')
    is_named_character = fields.Boolean()
    magic_level = fields.Char(
        string="Magic Level",
        compute='_compute_magic_level', readonly=False, store=True,
    )
    magic_domain_ids = fields.Many2many(
        'wtow.magic', string="Domains",
        compute='_compute_magic_domain_ids', readonly=False, store=True,
    )
    # main profile content
    rule_ids = fields.Many2many(
        'wtow.rule', string="Rules",
        domain="['|', ('faction_id', '=', faction_id), ('faction_id', '=', False)]",
        compute='_compute_rule_ids', readonly=False, store=True,
    )
    equipment_ids = fields.Many2many(
        'wtow.equipment', string="Equipment",
        domain="['|', ('faction_id', '=', faction_id), ('faction_id', '=', False)]",
    )
    armor = fields.Char(
        string="Armor",
        compute='_compute_armor', readonly=False, store=True,
    )
    # other profiles
    mixed_min_cmp = fields.Integer()
    mixed_max_cmp = fields.Integer()
    mixed_equipment_ids = fields.Many2many(
        'wtow.equipment', 'wtow_unit_mixed_equipment_ids_rel',
        string="Equipment (Other)",
        domain="['|', ('faction_id', '=', faction_id), ('faction_id', '=', False)]",
    )
    crew_size_default = fields.Integer("Crew")
    crew_max_size = fields.Integer("Crew Max Size")
    crew_equipment_ids = fields.Many2many(
        'wtow.equipment', "wtow_unit_crew_equipment_ids_rel",
        string="Crew Equipment",
        domain="['|', ('faction_id', '=', faction_id), ('faction_id', '=', False)]",
    )
    mount_equipment_ids = fields.Many2many(
        'wtow.equipment', "wtow_unit_mount_equipment_ids_rel",
        string="Mount Equipment",
        domain="['|', ('faction_id', '=', faction_id), ('faction_id', '=', False)]",
    )
    mount_size_default = fields.Integer("Crew")
    mount_max_size = fields.Integer("Crew Max Size")
    # construct, options
    option_ids = fields.One2many(
        'wtow.unit.option', 'unit_id', string="Options",
    )
    option_html = fields.Html(string="Options Summary", compute='_compute_option_html')

    @api.depends('profile_main_id')
    def _compute_name(self):
        for unit in self:
            unit.name = unit.name or unit.profile_main_id.name

    @api.depends('profile_ids')
    def _compute_faction_id(self):
        for unit in self.filtered(lambda u: not u.faction_id):
            if not unit.profile_ids:
                unit.faction_id = False
                continue
            unit.faction_id = unit.profile_ids[0].faction_id

    @api.depends('profile_ids')
    def _compute_unit_category_id(self):
        for unit in self.filtered(lambda u: not u.unit_category_id):
            if not unit.profile_ids:
                unit.unit_category_id = False
                continue
            unit.unit_category_id = unit.profile_ids[0].unit_category_id

    @api.depends('profile_main_id', 'profile_mixed_id')
    def _compute_profile_ids(self):
        for unit in self:
            unit.profile_ids = (
                unit.profile_main_id |
                unit.option_ids.command_profile_id |
                unit.profile_cha_ids |
                unit.profile_mixed_id |
                unit.profile_crew_id |
                unit.profile_mount_id
            )

    @api.depends('profile_ids')
    def _compute_profile_multi(self):
        for unit in self:
            unit.profile_multi = bool(unit.profile_cha_ids) or bool(unit.profile_mixed_id) or bool(unit.profile_crew_id) or bool(unit.profile_mount_id)

    @api.depends('profile_ids')
    def _compute_profile_multi_option(self):
        for unit in self:
            unit.profile_multi_option = bool(unit.profile_mixed_id) or bool(unit.profile_crew_id)

    @api.depends('unit_category_id')
    def _compute_sizes(self):
        for unit in self:
            if unit.is_character or unit.unit_category_id.name in ['warmachine', 'mons', 'mons_heavy']:
                unit.min_size = 1
                unit.max_size = 1
            elif unit.unit_category_id.name.startswith('cav'):
                unit.min_size = 5
                unit.max_size = False
            elif unit.unit_category_id.name == 'cha_heavy':
                unit.min_size = 1
                unit.max_size = 1
            elif unit.unit_category_id.name == 'cha_light':
                unit.min_size = 1
                unit.max_size = 5
            else:
                unit.min_size = 10
                unit.max_size = False

    @api.depends('min_size', 'max_size')
    def _compute_size_fixed(self):
        self.size_fixed = False
        for unit in self:
            if unit.min_size and unit.max_size and unit.min_size == unit.max_size:
                unit.size_fixed = True

    @api.depends('profile_main_id')
    def _compute_magic_domain_ids(self):
        for unit in self:
            unit.magic_level = unit.profile_main_id.magic_level

    @api.depends('profile_main_id')
    def _compute_magic_domain_ids(self):
        for unit in self:
            unit.magic_domain_ids = unit.profile_main_id.magic_domain_ids

    @api.depends('profile_main_id')
    def _compute_rule_ids(self):
        for unit in self:
            unit.rule_ids = [(5, 0)] + [
                (4, rule.id) for rule in unit.profile_main_id.rule_ids
            ] + [
                (4, rule.id) for rule in unit.profile_mount_id.rule_ids
            ]

    @api.depends('equipment_ids', 'rule_ids')
    def _compute_armor(self):
        for unit in self:
            gain = 0
            for equipment in unit.equipment_ids.filtered('armor'):
                gain += equipment._get_armor_gain()
            for rule in unit.rule_ids.filtered('equipment_armor'):
                gain += self.env['wtow.equipment']._get_armor_gain(armor_value=rule.equipment_armor)
            if unit.profile_mount_id:
                gain += 1
            if gain:
                unit.armor = f'{7 - gain}+'
            else:
                unit.armor = ''

    @api.depends('option_ids')
    def _compute_option_html(self):
        void = self.filtered(lambda u: not u.option_ids)
        void.option_html = ''
        for unit in (self - void):
            unit_option_html_list = []
            for group_name, group_options in unit.option_ids.grouped('option_group').items():
                group_html_list = []
                prefix = ''

                suboptions = group_options.filtered(lambda o: o.option_required_id).grouped('option_required_id')

                if group_name is not False:
                    if unit.option_ids[0].option_group_mandatory:
                        group_html_list.append('You must choose one of the following')
                    else:
                        group_html_list.append('You may choose')
                    prefix = '<span class="me-2"/>'

                for option in group_options.filtered(lambda o: not o.option_required_id):
                    option_descr = Markup(f'{prefix}{option.description}')
                    group_html_list.append(option_descr)
                    for suboption in suboptions.get(option, []):
                        new_prefix = f'{prefix}In which case: '
                        option_descr = Markup(f'{new_prefix}{suboption.description}')
                        group_html_list.append(option_descr)

                unit_option_html_list.append(Markup('<br />').join(group_html_list))

            unit.option_html = Markup('<br />').join(unit_option_html_list)
