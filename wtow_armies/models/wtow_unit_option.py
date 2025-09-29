from markupsafe import Markup

from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import (
    get_wtow_options_dict,
    get_wtow_options_select,
    get_wtow_equipment_keys_select,
)
from odoo.tools.translate import _


class WToWUnitOption(models.Model):
    _name = 'wtow.unit.option'
    _description = "Unit Option (Command, weapons, ...)"
    _order = 'unit_id asc, id asc'

    # army
    unit_id = fields.Many2one('wtow.unit', required=True, ondelete="cascade")
    profile_id = fields.Many2one(
        'wtow.profile', string="Applies To",
        help="Set when option applies to mixed profiles, mounts, ..."
    )
    faction_id = fields.Many2one('wtow.faction', related='unit_id.faction_id', store=True)
    # type
    option_key = fields.Selection(
        selection=get_wtow_options_select,
        required=True,
    )
    option_group = fields.Char()
    option_group_mandatory = fields.Boolean()
    option_group_ids = fields.Many2many(
        'wtow.unit.option', compute='_compute_option_group_ids',
        string="Other Choices",
    )
    is_command = fields.Boolean(string="Command", compute='_compute_options')
    is_character = fields.Boolean(string="Character", compute='_compute_options')
    is_equipment = fields.Boolean(string="Weapon", compute='_compute_options')
    is_magic = fields.Boolean(string="Magic", compute='_compute_options')
    is_mount = fields.Boolean(string="Mount", compute='_compute_options')
    is_rule = fields.Boolean(string="Rule", compute='_compute_options')
    cost = fields.Integer()
    cost_type = fields.Selection(
        [
            ('unit', "Per Unit"),
            ('model', "Per Model"),
            ('model_free', "Each Model"),
            ('crew', "Per Crew"),
        ], string="Cost Type",
        compute='_compute_cost_type', precompute=True,
        readonly=False, required=True, store=True,
    )
    description = fields.Html(compute='_compute_description')
    # description_str = fields.Html(compute='_compute_description')
    # option limit
    limit_count = fields.Integer()
    limit_points = fields.Integer()
    option_required_id = fields.Many2one(
        'wtow.unit.option',
        help="Requires this option to be taken before",
    )
    # info / sub options
    # -- command group
    command_count = fields.Integer(
        compute='_compute_command_count', readonly=False, store=True,
    )
    command_replace = fields.Boolean(
        compute='_compute_command_replace', readonly=False, store=True,
    )
    command_profile_id = fields.Many2one('wtow.profile', string="Character")
    # -- mount
    mount_profile_id = fields.Many2one('wtow.profile', string="Mount")
    # -- equipment
    equipment_new_key = fields.Selection(
        selection=get_wtow_equipment_keys_select,
    )
    equipment_replace_key = fields.Selection(
        selection=get_wtow_equipment_keys_select,
    )
    equipment_new_id = fields.Many2one(
        'wtow.equipment', string="Adds Equipment",
        compute='_compute_equipment_new_id', readonly=False, store=True,
        help="Grants a new equipment to the unit",
    )
    equipment_replace_id = fields.Many2one(
        'wtow.equipment', string="Replaces Equipment",
        compute='_compute_equipment_replace_id', readonly=False, store=True,
        help="Grants a new equipment to the unit",
    )
    # -- magic objects
    obj_cost_max = fields.Integer()
    # -- rule
    rule_new_id = fields.Many2one(
        'wtow.rule', string="Adds Rule",
        help="Grants a new rule to the unit",
    )
    rule_replace_id = fields.Many2one(
        'wtow.rule', string="Replaces Rule",
        help="Removes the rule from the unit",
    )

    @api.depends('option_key')
    @api.depends_context('unit_option_name_count')
    def _compute_display_name(self):
        options_dict = get_wtow_options_dict(self.env)
        for option in self:
            if option.is_mount:
                opt_name = _("Mount: %(name)s", name=option.mount_profile_id.name)
                option.display_name = f'{opt_name} ({option.cost})'
            elif option.option_key == 'cha_add':
                if option.command_count == 1:
                    opt_name = _("Add 1 %(name)s", name=option.command_profile_id.name)
                else:
                    opt_name = _("Add up to %(count)s %(name)s", count=option.command_count, name=option.command_profile_id.name)
                option.display_name = f'{opt_name} ({option.cost})'
            elif option.is_equipment:
                if option.equipment_replace_id:
                    opt_name = _("%(old)s -> %(new)s", old=option.equipment_replace_id.name, new=option.equipment_new_id.name)
                else:
                    opt_name = option.equipment_new_id.name
                option.display_name = f'{opt_name} ({option.cost})'
            elif option.is_magic:
                if option.option_key == 'obj_all':
                    option.display_name = _("Magic Objects (max %(limit)s)", limit=option.obj_cost_max)
                else:
                    option.display_name = _("Magic Standard (max %(limit)s)", limit=option.obj_cost_max)
            elif option.is_rule:
                if option.rule_replace_id:
                    opt_name = _("%(old)s -> %(new)s", old=option.rule_replace_id.name, new=option.rule_new_id.name)
                else:
                    opt_name = option.rule_new_id.name
                option.display_name = f'{opt_name} ({option.cost})'
            else:
                count = self.env.context.get('unit_option_name_count', 1) if not option.is_command else 1
                option.display_name = f'{options_dict[option.option_key]} ({option.cost * count})'

    @api.depends('option_key')
    def _compute_cost_type(self):
        for option in self.filtered(lambda o: not o.cost_type):
            if option.is_magic or option.is_command or option.is_character:
                option.cost_type = 'unit'
            else:
                option.cost_type = 'model'

    @api.depends('option_key')
    def _compute_description(self):
        options_dict = get_wtow_options_dict(self.env)
        for option in self:
            option_key = option.option_key

            if option.unit_id.is_character:
                if not option.limit_count:
                    cat_name = _("The character")
                else:
                    cat_name = _("character")
            elif option.cost_type == 'model' and option.unit_id.profile_multi_option:
                if option.profile_id:
                    cat_name = _("Each %(name)s", name=option.profile_id.name)
                else:
                    cat_name = _("Each %(name)s", name=option.unit_id.profile_main_id.name)
            elif option.cost_type == 'model_free':
                cat_name = _("Each model of the unit")
            else:
                if option_key == 'crew_equipment_new':
                    cat_name = _("Each %(name)s", name=option.profile_id.name)
                elif option.profile_id:
                    cat_name = _("A %(name)s", name=option.profile_id.name)
                elif not option.limit_count:
                    cat_name = _("The unit")
                else:
                    cat_name = _("unit")

            if option.limit_count and option.limit_points:
                txt = _(
                    "0-%(limit_count)s %(cat_name)s per %(limit_points)s army's points value can",
                    limit_count=option.limit_count,
                    cat_name=cat_name,
                    limit_points=option.limit_points,
                )
            elif option.limit_count:
                txt = _(
                    "0-%(limit_count)s %(cat_name)s can",
                    limit_count=option.limit_count,
                    cat_name=cat_name,
                )
            elif option.limit_points:
                txt = _(
                    "1 %(cat_name)s per %(limit_points)s army's points value can",
                    cat_name=cat_name,
                    limit_points=option.limit_points,
                )
            else:
                txt = _("%(cat_name)s can", cat_name=cat_name)
            txt += " "

            # command
            if option_key == 'com_champ':
                txt += _("promote 1 figurine into <strong>Champion</strong>")
            elif option_key == 'com_mus':
                txt += _("promote 1 figurine into <strong>Musician</strong>")
            elif option_key == 'com_std':
                txt += _("promote 1 figurine into <strong>Standard Bearer</strong>")

            # character
            elif option_key == 'cha_add':
                txt += _(
                    "include 0-%(count)s <strong>%(incl_name)s</strong> ",
                    count=option.command_count, incl_name=option.command_profile_id.name,
                )

            # equipment
            elif option.is_equipment or option_key == 'crew_equipment_new':
                if option.equipment_replace_id:
                    txt += _(
                        "replace <strong>%(old)s</strong> by <strong>%(new)s</strong>",
                        old=option.equipment_replace_id.name, new=option.equipment_new_id.name,
                    )
                else:
                    txt += _("take <strong>%(equipment)s</strong> ", equipment=option.equipment_new_id.name)

            # magic
            elif option_key == 'magic_level':
                txt += _("gain a magic level")

            # mount
            elif option.is_mount:
                if option_key == 'mount_add':
                    txt += _("add an additional <strong>%(mount_name)s</strong>", mount_name=option.mount_profile_id.name)
                else:
                    txt += _("be mounted on <strong>%(mount_name)s</strong>", mount_name=option.mount_profile_id.name)

            # magic object
            elif option_key == 'obj_all':
                txt += _("take <strong>magical objects</strong> up to %(cost)s points", cost=option.obj_cost_max)
            elif option_key == 'obj_std':
                txt += _("take <strong>a magical standard</strong> up to %(cost)s points", cost=option.obj_cost_max)

            # rule tweaks
            elif option.is_rule:
                if option.equipment_replace_id:
                    txt += _(
                        "exchange their <strong>%(equipment)s</strong> by <strong>%(new)s</strong>",
                        equipment=option.equipment_replace_id.name, new=option.rule_new_id.name,
                    )
                elif option.rule_replace_id:
                    txt += _(
                        "exchange the rule <strong>%(old)s</strong> by <strong>%(new)s</strong>",
                        old=option.rule_replace_id.name, new=option.rule_new_id.name,
                    )
                else:
                    txt += _("gain the special rule <strong>%(new)s</strong>", new=option.rule_new_id.name)
            else:
                txt += options_dict[option_key]

            # cost details
            if option.option_key.startswith('obj'):
                cost_txt = ""
            elif option.unit_id.is_character:
                if not option.cost:
                    cost_txt = _("(free)")
                else:
                    cost_txt = f"({option.cost})"
            else:
                if not option.cost:
                    cost_txt = _("(free)")
                elif option.cost_type == 'unit':
                    cost_txt = _("(%(cost)s / unit)", cost=option.cost)
                elif option.cost_type == 'crew':
                    cost_txt = _("(%(cost)s / crew)", cost=option.cost)
                elif option_key == 'cha_add':
                    cost_txt = _("(%(cost)s each)", cost=option.cost)
                else:
                    cost_txt = _("(%(cost)s / model)", cost=option.cost)
            option.description = Markup(f'<span>{txt} {cost_txt}</span>')

    @api.depends('option_group', 'unit_id')
    def _compute_option_group_ids(self):
        with_group = self.filtered('option_group')
        (self - with_group).option_group_ids = []
        for option in with_group:
            option.option_group_ids = (self.search(
                [
                    ('unit_id', '=', option.unit_id.id),
                    ('option_group', '=', option.option_group),
                ],
            ) - option).ids

    @api.depends('option_key')
    def _compute_options(self):
        for option in self:
            option.is_command = option.option_key.startswith('com_')
            option.is_character = option.option_key.startswith('cha_')
            option.is_equipment = option.option_key.startswith('equipment_')
            option.is_magic = option.option_key.startswith('obj_')
            option.is_mount = option.option_key.startswith('mount')
            option.is_rule = option.option_key.startswith('unit_rule_')

    @api.depends('option_key')
    def _compute_command_count(self):
        is_command = self.filtered(lambda o: o.is_command or o.is_character)
        (self - is_command).command_count = 0
        is_command.command_count = 1

    @api.depends('option_key')
    def _compute_command_replace(self):
        is_command = self.filtered(lambda o: o.is_command or o.is_character)
        (self - is_command).command_replace = False
        for option in is_command:
            option.command_replace = option.option_key.startswith('com')

    @api.depends('equipment_new_key')
    def _compute_equipment_new_id(self):
        for option in self.filtered(lambda o: not o.equipment_new_id):
            if not option.equipment_new_key:
                continue
            if option.equipment_new_key.startswith(('arm', 'wea')):
                option.equipment_new_id = self.env.ref(f'wtow_armies.wtow_equipment_{option.equipment_new_key}').id

    @api.depends('equipment_replace_key')
    def _compute_equipment_replace_id(self):
        for option in self.filtered(lambda o: not o.equipment_replace_id):
            if not option.equipment_replace_key:
                continue
            if option.equipment_replace_key.startswith(('arm', 'wea')):
                option.equipment_replace_id = self.env.ref(f'wtow_armies.wtow_equipment_{option.equipment_replace_key}').id
