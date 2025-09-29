from odoo import api, fields, models


class WToWFaction(models.Model):
    _name = 'wtow.faction'
    _description = "Faction"
    _order = 'name asc'

    name = fields.Char(translate=True)
    short_name = fields.Char(translate=True)
    active = fields.Boolean(default=True)
    source_id = fields.Many2one(
        'wtow.source', string="Source", ondelete='restrict', required=True,
        default=lambda self: self.env.ref('wtow_armies.wtow_source_ravening_hordes').id,
    )
    # configuration sets
    set_ids = fields.One2many('wtow.faction.set', 'faction_id')
    set_count = fields.Integer(compute='_compute_set_count')
    # units
    unit_ids = fields.One2many('wtow.unit', 'faction_id')
    unit_count = fields.Integer(compute='_compute_unit_count')
    # lists
    list_ids = fields.One2many('wtow.list', 'faction_id')
    list_count = fields.Integer(compute='_compute_list_count')
    # rules
    rule_ids = fields.One2many('wtow.rule', compute='_compute_rule_info')
    rule_count = fields.Integer(compute='_compute_rule_info')
    # equipments
    equipment_ids = fields.One2many('wtow.equipment', compute='_compute_equipment_info')
    equipment_count = fields.Integer(compute='_compute_equipment_info')

    @api.depends('set_ids')
    def _compute_set_count(self):
        for faction in self:
            faction.set_count = len(faction.set_ids)

    @api.depends('unit_ids')
    def _compute_unit_count(self):
        for faction in self:
            faction.unit_count = len(faction.unit_ids)

    @api.depends('list_ids')
    def _compute_list_count(self):
        for faction in self:
            faction.list_count = len(faction.list_ids)

    @api.depends('name')
    def _compute_rule_info(self):
        for faction in self:
            rules = faction.env['wtow.rule'].search(
                ['|', ('faction_id', '=', False), ('faction_id', '=', faction.id)]
            )
            faction.rule_ids = rules.ids
            faction.rule_count = len(rules)

    @api.depends('name')
    def _compute_equipment_info(self):
        for faction in self:
            equipments = faction.env['wtow.equipment'].search(
                ['|', ('faction_id', '=', False), ('faction_id', '=', faction.id)]
            )
            faction.equipment_ids = equipments.ids
            faction.equipment_count = len(equipments)
