from odoo import api, fields, models


class WToWMagic(models.Model):
    _name = 'wtow.magic'
    _description = "Magic Domain"
    _order = 'name asc'

    name = fields.Char(translate=True)
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        ondelete='cascade',
        help="Optional: specific to a faction",
    )
    faction_set_id = fields.Many2one(
        'wtow.faction.set', string="Army Composition",
        ondelete='cascade',
        help="Optional: linked to a specific army composition choice",
    )
    source_id = fields.Many2one(
        'wtow.source', string="Source",
        ondelete='restrict', required=True,
        compute='_compute_source_id', precompute=True, readonly=False, store=True,
    )
    spell_ids = fields.Many2many(
        'wtow.magic.spell', 'magic_domain_id', string="Spells",
    )

    @api.depends('faction_id')
    def _compute_source_id(self):
        for equipment in self:
            equipment.source_id = self.env['wtow.source']._get_default_source(
                faction=equipment.faction_id,
                faction_set=equipment.faction_set_id,
            )
