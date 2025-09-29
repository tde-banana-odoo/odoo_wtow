from odoo import api, fields, models


class WToWLPresetUnitOption(models.Model):
    _name = 'wtow.preset.unit.option'
    _description = "Preset Unit Specific Option"
    _order = 'preset_id asc, option_id asc, id desc'
    _table = 'wtow_preset_unit_option'

    preset_id = fields.Many2one(
        'wtow.preset.unit', string="Preset Unit",
        ondelete='cascade', required=True, index='btree',
    )
    option_id = fields.Many2one(
        'wtow.unit.option', string="Option",
        ondelete='cascade', required=True, index='btree',
    )
    count = fields.Integer(default=1)
    cost = fields.Integer(compute='_compute_cost')
    equipment_ids = fields.Many2many('wtow.equipment')

    @api.depends('preset_id', 'option_id', 'count')
    def _compute_cost(self):
        void = self.filtered(lambda e: not e.entry_id or not e.option_id or not e.count)
        void.cost = 0
        for entry in self - void:
            entry.cost = entry.option_id.cost * entry.count
