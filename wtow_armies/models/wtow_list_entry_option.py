from odoo import api, fields, models


class WToWListEntryOption(models.Model):
    _name = 'wtow.list.entry.option'
    _description = "Entry Specific Option"
    _order = 'entry_id asc, option_id asc, id desc'
    _table = 'wtow_list_entry_option'

    entry_id = fields.Many2one(
        'wtow.list.entry', string="Entry",
        ondelete='cascade', required=True, index='btree',
    )
    option_id = fields.Many2one(
        'wtow.unit.option', string="Option",
        ondelete='cascade', required=True, index='btree',
    )
    cost = fields.Integer(compute='_compute_cost')
    # option data
    is_character = fields.Boolean(related='option_id.is_character')
    is_magic = fields.Boolean(related='option_id.is_magic')
    is_model_free = fields.Boolean(compute='_compute_is_model_free')
    to_configure = fields.Boolean(compute='_compute_to_configure', readonly=False, store=True)
    # option-based choices
    character_count = fields.Integer(default=1)
    magic_equipment_available_ids = fields.Many2many(
        'wtow.equipment', string="Available Magic Objects",
        compute='_compute_magic_equipment_available_ids',
    )
    magic_equipment_ids = fields.Many2many(
        'wtow.equipment', string="Magical Objects",
        domain="[('id', 'in', magic_equipment_available_ids)]",
    )

    @api.depends('character_count', 'entry_id', 'option_id', 'magic_equipment_ids')
    def _compute_cost(self):
        void = self.filtered(lambda e: not e.entry_id or not e.option_id)
        void.cost = 0
        for entry in self - void:
            if entry.is_magic:
                entry.cost = sum(entry.magic_equipment_ids.mapped('cost'))
            elif entry.is_character:
                entry.cost = entry.option_id.cost * entry.character_count
            elif entry.option_id.cost_type == 'model':
                entry.cost = entry.option_id.cost * entry.entry_id.unit_count
            else:
                entry.cost = entry.option_id.cost

    @api.depends('option_id')
    def _compute_is_model_free(self):
        for entry_option in self:
            entry_option.is_model_free = entry_option.option_id.cost_type == 'model_free'

    @api.depends('option_id')
    def _compute_to_configure(self):
        for entry_option in self:
            entry_option.to_configure = entry_option.option_id.cost_type == 'model_free' or entry_option.is_magic or entry_option.is_character

    @api.depends('entry_id', 'option_id')
    def _compute_magic_equipment_available_ids(self):
        for entry_option in self:
            if entry_option.option_id.option_key == 'obj_all':
                entry_option.magic_equipment_available_ids = self.env['wtow.equipment'].search([('is_magic', '=', True)])
            elif entry_option.option_id.option_key == 'obj_std':
                entry_option.magic_equipment_available_ids = self.env['wtow.equipment'].search([('is_magic', '=', True), ('equipment_type', '=', 'obj_std')])
            else:
                entry_option.magic_equipment_available_ids = []
