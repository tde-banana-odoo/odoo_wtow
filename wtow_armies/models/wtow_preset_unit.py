from odoo import api, fields, models


class WToWPresetUnit(models.Model):
    _name = 'wtow.preset.unit'
    _description = "Preset Unit"
    _order = 'faction_id desc, unit_sequence asc'
    _rec_name = 'name'

    name = fields.Char(
        string="Name", translate=True,
        compute='_compute_name', readonly=False, store=True,
    )
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        required=True, ondelete="cascade", index='btree',
        compute='_compute_faction_id', readonly=False, store=True, precompute=True,
    )
    cost = fields.Integer(compute='_compute_cost')
    # unit line
    preset_equipment_ids = fields.Many2many(
        'wtow.equipment', string="Equipment",
        compute='_compute_preset_equipment_ids', store=True,
    )
    unit_category_id = fields.Many2one(
        'wtow.unit.category', string="Category",
        related='unit_id.unit_category_id', store=True,
    )
    unit_count = fields.Integer(string="Count", default=1)
    unit_id = fields.Many2one(
        'wtow.unit', required=False, ondelete='cascade',
        domain="[('faction_id', '=', faction_id)]",
    )
    unit_sequence = fields.Integer(related='unit_id.sequence', store=True)
    preset_option_ids = fields.One2many(
        'wtow.preset.unit.option', 'preset_id',
        copy=True,
    )
    option_ids = fields.Many2many(
        'wtow.unit.option', 'wtow_preset_unit_option', string="Options",
        compute='_compute_option_ids', inverse='_inverse_option_ids',
        copy=False, store=False,
        domain="[('unit_id', '=', unit_id)]",
        depends=['preset_option_ids'],
    )

    @api.depends('unit_id')
    def _compute_name(self):
        for preset in self.filtered(lambda e: not e.name):
            preset.name = preset.unit_id.name

    @api.depends('unit_id', 'unit_count', 'option_ids')
    def _compute_cost(self):
        for preset in self:
            preset.cost = (
                (preset.unit_id.cost * preset.unit_count) +
                (sum(preset_option.cost for preset_option in preset.preset_option_ids))
            )

    @api.depends('unit_id', 'preset_option_ids')
    def _compute_preset_equipment_ids(self):
        void = self.filtered(lambda e: not e.unit_id)
        void.preset_equipment_ids = []
        for preset in (self - void):
            commands = [(5, 0)] + [
                (4, equipment.id) for equipment in preset.unit_id.equipment_ids
            ]
            for option in preset.option_ids:
                if option.is_equipment:
                    commands += [(4, option.equipment_new_id.id)]
                    if option.equipment_replace_id:
                        commands += [(3, option.equipment_replace_id.id)]
            preset.preset_equipment_ids = commands

    @api.depends('preset_option_ids')
    def _compute_option_ids(self):
        for preset in self:
            preset.option_ids = preset.preset_option_ids.option_id

    def _inverse_option_ids(self):
        for preset in self:
            to_remove = [
                (3, preset_option.id)
                for preset_option in preset.preset_option_ids.filtered(lambda e: e.option_id not in preset.option_ids)
            ]
            to_add = []
            for option in preset.option_ids.filtered(lambda o: o not in preset.preset_option_ids.option_id):
                to_add += [
                    (0, 0, {
                        'preset_id': preset.id,
                        'option_id': option.id,
                        'count': 1,
                    })
                ]
            preset.preset_option_ids = to_remove + to_add
