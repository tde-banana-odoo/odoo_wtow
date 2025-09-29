from odoo import api, fields, models
from odoo.tools.translate import _


class WToWRule(models.Model):
    _name = 'wtow.rule'
    _description = "Rule"
    _order = 'faction_id asc, faction_set_id asc, category asc, name asc'

    name = fields.Char(translate=True)
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        ondelete='cascade',
        help="Optional: rule specific to a faction",
    )
    faction_set_id = fields.Many2one(
        'wtow.faction.set', string="Army Composition",
        ondelete='cascade',
        help="Optional: linked to a specific army composition choice",
    )
    source_id = fields.Many2one(
        'wtow.source', string="Rule Source",
        ondelete='restrict', required=True,
        compute='_compute_source_id', precompute=True, readonly=False, store=True,
    )
    category = fields.Selection(
        selection=[
            ('combat', "Combat"),
            ('deployment', "Deployment"),
            ('magic', "Magic"),
            ('move', "Move"),
            ('psy', "Psychology"),
            ('rule', "Special Rule"),
            ('shoot', "Shooting"),
        ], required=True, default='combat',
    )
    source = fields.Selection(
        selection=[
            # unit
            ('army', "Army"),
            ('category', "Category"),
            ('character', "Character"),
            ('unit', "Unit"),
            # equipment
            ('weapon', "Weapon"),
            ('missile', "Missile Weapon"),
            ('armor', "Armor"),
            ('standard', "Standard"),
            ('talisman', "Talisman"),
            ('enchanted', "Enchanted Item"),
            ('arcane', "Arcane Item"),
        ], string="Source",
        compute='_compute_source', precompute=True, required=True, store=True,
    )
    is_note = fields.Boolean("Displayed as extra note")
    is_specific = fields.Boolean("Specific")
    implied_rule_ids = fields.Many2many(
        'wtow.rule', 'main_rule_id', 'implied_rule_id', 'wtow_rule_implied_rule_rel',
        string="Implied Rules",
        help="Standard rules implied by custom or complex rules, for help purpose",
    )
    description = fields.Html(translate=True)
    # potential effect
    equipment_ap = fields.Char()
    equipment_armor = fields.Char()
    equipment_profile = fields.Char()
    defense_regeneration = fields.Char()
    defense_ward_save = fields.Char()
    effect_profile = fields.Text(compute='_compute_effect_profile')
    # usage
    specific_unit_id = fields.Many2one(
        'wtow.unit', string="Owner",
        help="Specific to this unit",
    )
    specific_equipment_id = fields.Many2one(
        'wtow.equipment', string="Specific To",
        compute='_compute_specific_equipment_id', readonly=False, store=True,
        help="Specific to this equipment",
    )
    equipment_ids = fields.Many2many(
        'wtow.equipment', string="Used By (Equipments)",
    )
    equipment_count = fields.Integer(compute='_compute_equipment_count')
    unit_ids = fields.Many2many(
        'wtow.unit', string="Used By (Units)",
    )
    unit_count = fields.Integer(compute='_compute_unit_count')

    @api.depends('faction_id', 'faction_set_id')
    def _compute_source_id(self):
        for equipment in self:
            equipment.source_id = self.env['wtow.source']._get_default_source(
                faction=equipment.faction_id,
                faction_set=equipment.faction_set_id,
            )

    @api.depends('category')
    def _compute_source(self):
        for rule in self:
            rule.source = 'unit'

    @api.depends('equipment_armor', 'equipment_profile', 'defense_regeneration', 'defense_ward_save')
    def _compute_effect_profile(self):
        for rule in self:
            if rule.equipment_armor:
                rule.effect_profile = _("Armor %(armor)s", armor=rule.equipment_armor)
            elif rule.defense_regeneration:
                rule.effect_profile = _("Regeneration %(regen)s", regen=rule.defense_regeneration)
            elif rule.defense_ward_save:
                rule.effect_profile = _("Ward Save %(ward_save)s", ward_save=rule.defense_ward_save)
            else:
                rule.effect_profile = False

    @api.depends('equipment_ids', 'is_specific')
    def _compute_specific_equipment_id(self):
        for rule in self:
            if len(rule.equipment_ids) == 1 and (
                rule.is_specific or
                (rule.is_note and rule.equipment_ids.is_magic)
            ):
                rule.specific_equipment_id = rule.equipment_ids[0]

    @api.depends('equipment_ids')
    def _compute_equipment_count(self):
        for rule in self:
            rule.equipment_count = len(rule.equipment_ids)

    @api.depends('unit_ids')
    def _compute_unit_count(self):
        for rule in self:
            rule.unit_count = len(rule.unit_ids)
