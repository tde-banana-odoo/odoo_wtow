from markupsafe import Markup

from odoo import api, fields, models
from odoo.tools.translate import _


class WToWFactionSet(models.Model):
    _name = 'wtow.faction.set'
    _description = "Army Composition"
    _order = 'name asc'

    name = fields.Char(translate=True)
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        ondelete='cascade', required=True,
    )
    is_infamy = fields.Boolean('Infamy List')
    source_id = fields.Many2one(
        'wtow.source', string="Source",
        ondelete='restrict', required=True,
        compute='_compute_source_id', precompute=True, readonly=False, store=True,
    )
    # faction set rules
    set_rule_ids = fields.One2many('wtow.faction.rule', 'faction_set_id')
    set_rule_count = fields.Integer(compute='_compute_set_rule_count')
    set_rule_description = fields.Html(compute='_compute_set_rule_description')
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

    @api.depends('faction_id', 'name')
    def _compute_display_name(self):
        for faction_set in self:
            faction_set.display_name = _(
                "%(set_name)s (%(faction_short)s)",
                set_name=faction_set.name,
                faction_short=faction_set.faction_id.short_name,
            )

    @api.depends('faction_id')
    def _compute_source_id(self):
        for faction_set in self:
            faction_set.source_id = self.env['wtow.source']._get_default_source(
                faction=faction_set.faction_id
            )

    @api.depends('set_rule_ids')
    def _compute_set_rule_count(self):
        for faction_set in self:
            faction_set.set_rule_count = len(faction_set.set_rule_ids)

    @api.depends('set_rule_ids')
    def _compute_set_rule_description(self):
        for faction_set in self:
            description = Markup("")
            current_slot = None
            for rule in faction_set.set_rule_ids:
                if rule.slot_id != current_slot:
                    current_slot = rule.slot_id
                    description += Markup(f"<h4>{current_slot.display_name}</h4>")
                description += (rule.description)
            faction_set.set_rule_description = description

    @api.depends('unit_ids')
    def _compute_unit_count(self):
        for faction_set in self:
            faction_set.unit_count = len(faction_set.unit_ids)

    @api.depends('list_ids')
    def _compute_list_count(self):
        for faction_set in self:
            faction_set.list_count = len(faction_set.list_ids)

    @api.depends('name')
    def _compute_rule_info(self):
        for faction_set in self:
            rules = faction_set.env['wtow.rule'].search(
                ['|', ('faction_id', '=', False), ('faction_id', '=', faction_set.faction_id.id)]
            )
            faction_set.rule_ids = rules.ids
            faction_set.rule_count = len(rules)

    @api.depends('name')
    def _compute_equipment_info(self):
        for faction_set in self:
            equipments = faction_set.env['wtow.equipment'].search(
                ['|', ('faction_id', '=', False), ('faction_id', '=', faction_set.faction_id.id)]
            )
            faction_set.equipment_ids = equipments.ids
            faction_set.equipment_count = len(equipments)

    def _find_potential_slots_for_unit(self, unit):
        self.ensure_one()
        slots = self.env['wtow.unit.slot']
        for rule in self.set_rule_ids:
            if unit in rule.entry_ids.unit_ids:
                slots |= rule.slot_id
        return slots

    def _find_slot_for_unit(self, unit):
        self.ensure_one()
        slot = self.env['wtow.unit.slot']
        for rule in self.set_rule_ids:
            if unit in rule.entry_ids.unit_ids:
                slot = rule.slot_id
                break
        return slot
