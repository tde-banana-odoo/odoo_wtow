from odoo import fields, models


class WToWFactionRuleEntry(models.Model):
    _name = 'wtow.faction.rule.entry'
    _description = "Faction Composition Rule Line"
    _order = 'faction_rule_id asc, id asc'

    faction_rule_id = fields.Many2one(
        'wtow.faction.rule', string="Rule",
        ondelete='cascade', required=True,
    )
    unit_ids = fields.Many2many(
        'wtow.unit', 'wtow_faction_rule_unit_ids_rel',
        string="Units",
    )
    # optional limit
    limit_count = fields.Integer(string="Max Units")
    limit_points = fields.Integer(string="Per Points")
    # choice requirements
    required_unit_ids = fields.Many2many(
        'wtow.unit', 'wtow_faction_rule_required_unit_ids_rel',
        string="Required",
    )
    general_unit_ids = fields.Many2many(
        'wtow.unit', 'wtow_faction_rule_general_unit_ids_rel',
        string="General",
    )
