from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.translate import _


class WToWListEntry(models.Model):
    _name = 'wtow.list.entry'
    _description = "Army List Entry"
    _order = 'list_id desc, unit_slot_id asc, sequence asc'
    _rec_name = 'name'

    name = fields.Char(compute='_compute_name', readonly=False, store=True)
    custom_name = fields.Char()
    list_id = fields.Many2one('wtow.list', required=True, ondelete='cascade')
    faction_set_id = fields.Many2one('wtow.faction.set', related='list_id.faction_set_id', store=True)
    faction_id = fields.Many2one('wtow.faction', related='list_id.faction_id', store=True)
    sequence = fields.Integer("Sequence", default=10)
    cost = fields.Integer(compute='_compute_cost')
    # unit data
    unit_category_id = fields.Many2one(
        'wtow.unit.category', string="Category",
        related='unit_id.unit_category_id', store=True,
    )
    unit_count = fields.Integer(
        string="Count", compute='_compute_unit_count',
        readonly=False, store=True,
    )
    unit_available_ids = fields.Many2many(
        'wtow.unit', "Available Units",
        compute='_compute_unit_available_ids',
    )
    unit_id = fields.Many2one(
        'wtow.unit', required=False, ondelete='cascade',
        domain="[('id', 'in', unit_available_ids)]",
    )
    unit_slot_force_id = fields.Many2one(
        'wtow.unit.slot', string="Forced Slot",
        compute='_compute_unit_slot_force_id',
    )
    unit_slot_id = fields.Many2one(
        'wtow.unit.slot', string="Slot",
        compute='_compute_unit_slot_id', readonly=False, store=True,
        required=True, precompute=True,
    )
    # configuration
    entry_equipment_ids = fields.Many2many(
        'wtow.equipment', string="Equipment",
        compute='_compute_entry_equipment_ids', store=True,
    )
    option_ids = fields.Many2many(
        'wtow.unit.option', 'wtow_list_entry_option', string="Options",
        compute='_compute_option_ids', inverse='_inverse_option_ids',
        copy=False, store=False,
        domain="[('unit_id', '=', unit_id)]",
        depends=['entry_option_ids'],
    )
    # -- unit: configuration
    entry_option_ids = fields.One2many(
        'wtow.list.entry.option', 'entry_id',
        copy=True,
    )
    entry_option_configurator_ids = fields.One2many(
        'wtow.list.entry.option', 'entry_id',
        compute='_compute_entry_option_configurator_ids'
    )
    entry_option_other_ids = fields.One2many(
        'wtow.list.entry.option', 'entry_id',
        compute='_compute_entry_option_other_ids',
    )
    # option_character_count = fields.Integer()
    option_obj = fields.Boolean(compute='_compute_option_obj')
    option_obj_equipment_available_ids = fields.Many2many(
        'wtow.equipment', string="Available Magic Objects",
        compute='_compute_option_obj_equipment_available_ids',
    )
    option_obj_equipment_ids = fields.Many2many(
        'wtow.equipment', 'wtow_list_entry_obj_equipment_rel',
        string="Magic Objects",
        domain="[('id', 'in', option_obj_equipment_available_ids)]",
    )

    @api.constrains('option_ids')
    def _check_option_ids(self):
        for entry in self:
            groups = entry.mapped('option_ids.option_group')
            if len(set(filter(None, groups))) != len(list(filter(None, groups))):
                raise UserError(_('Opposite options chosen'))

    @api.depends('unit_id')
    def _compute_name(self):
        for entry in self.filtered(lambda e: not e.name):
            entry.name = entry.unit_id.name

    @api.depends('unit_id', 'unit_count', 'entry_option_ids')
    def _compute_cost(self):
        for entry in self:
            if entry.unit_id.cost_base_fixed:
                cost_diff = (
                    entry.unit_id.cost_profile_main * (entry.unit_count - entry.unit_id.min_size)
                )
            else:
                cost_diff = entry.unit_id.cost_profile_main * entry.unit_count

            entry.cost = (
                entry.unit_id.cost_base_fixed or 0 +
                cost_diff +
                (sum(entry_option.cost for entry_option in entry.entry_option_ids))
            )

    @api.depends('unit_id')
    def _compute_unit_count(self):
        for entry in self:
            entry.unit_count = entry.unit_id.min_size or 1

    @api.depends('unit_id', 'entry_option_ids')
    def _compute_entry_equipment_ids(self):
        void = self.filtered(lambda e: not e.unit_id)
        void.entry_equipment_ids = []
        for entry in (self - void):
            commands = [(5, 0)] + [
                (4, equipment.id) for equipment in entry.unit_id.equipment_ids
            ]
            for option in entry.option_ids:
                if option.is_equipment:
                    commands += [(4, option.equipment_new_id.id)]
                    if option.equipment_replace_id:
                        commands += [(3, option.equipment_replace_id.id)]
            entry.entry_equipment_ids = commands

    @api.depends('faction_set_id', 'unit_slot_force_id')
    def _compute_unit_available_ids(self):
        with_set = self.filtered('faction_set_id')
        (self - with_set).unit_available_ids = False
        for entry in with_set:
            if entry.unit_slot_force_id:
                rules = entry.faction_set_id.set_rule_ids.filtered(lambda r: r.slot_id == entry.unit_slot_force_id)
            else:
                rules = entry.faction_set_id.set_rule_ids
            entry.unit_available_ids = rules.entry_ids.unit_ids

    @api.depends_context('default_unit_slot_id')
    def _compute_unit_slot_force_id(self):
        self.unit_slot_force_id = self.env.context.get('default_unit_slot_id', False)

    @api.depends('faction_set_id', 'unit_id')
    def _compute_unit_slot_id(self):
        void = self.filtered(lambda e: not e.unit_id or not e.faction_set_id)
        for entry in (self - void):
            entry.unit_slot_id = entry.faction_set_id._find_slot_for_unit(entry.unit_id)

    @api.depends('entry_option_ids')
    def _compute_option_ids(self):
        for entry in self:
            entry.option_ids = entry.entry_option_ids.option_id

    def _inverse_option_ids(self):
        for entry in self:
            to_remove = [
                (3, entry_option.id)
                for entry_option in entry.entry_option_ids.filtered(lambda e: e.option_id not in entry.option_ids)
            ]
            to_add = []
            for option in entry.option_ids.filtered(lambda o: o not in entry.entry_option_ids.option_id):
                to_add += [
                    (0, 0, {
                        'character_count': 1 if option.is_character else 0,
                        'entry_id': entry.id,
                        'option_id': option.id,
                    })
                ]
            entry.entry_option_ids = to_remove + to_add

    @api.onchange('option_ids')
    def _onchange_option_ids(self):
        for entry in self:
            entry._compute_option_obj()
            entry._inverse_option_ids()
            entry._compute_cost()

    @api.depends('entry_option_ids')
    def _compute_entry_option_configurator_ids(self):
        for entry in self:
            entry.entry_option_configurator_ids = entry.entry_option_ids.filtered(lambda e: e.to_configure)

    @api.depends('entry_option_ids')
    def _compute_entry_option_other_ids(self):
        for entry in self:
            entry.entry_option_other_ids = entry.entry_option_ids.filtered(lambda e: not e.to_configure)

    @api.depends('entry_option_ids', 'unit_id')
    def _compute_option_obj_equipment_available_ids(self):
        magic_equipments = self.env['wtow.equipment'].search([('is_magic', '=', True)])
        for entry in self:
            has_mo = any(option.option_key == 'obj_all' for option in entry.option_ids)
            has_std = any(option.option_key == 'obj_std' for option in entry.option_ids)
            if has_mo and has_std:
                entry.option_obj_equipment_available_ids = magic_equipments.ids
            elif has_mo:
                entry.option_obj_equipment_available_ids = magic_equipments.filtered(
                    lambda e: e.equipment_type != 'obj_std'
                )
            elif has_std:
                entry.option_obj_equipment_available_ids = magic_equipments.filtered(
                    lambda e: e.equipment_type == 'obj_std'
                )
            else:
                entry.option_obj_equipment_available_ids = []

    @api.depends('entry_option_ids')
    def _compute_option_obj(self):
        for entry in self:
            entry.option_obj = any(
                option.is_magic for option in entry.option_ids
            )

    @api.onchange('option_obj_equipment_ids')
    def _onchange_option_obj_equipment_ids(self):
        for entry in self:
            print('cacaboup', entry, entry.option_obj_equipment_ids)
            magic_entry_options = entry.entry_option_ids.filtered(lambda e: e.is_magic)._origin
            print('->magic_entry_options', magic_entry_options)
            magic_entry_options.magic_equipment_ids = entry.option_obj_equipment_ids.ids
