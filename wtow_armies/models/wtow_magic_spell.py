from odoo import fields, models


class WToWMagicSpell(models.Model):
    _name = 'wtow.magic.spell'
    _description = "Spell"
    _order = 'magic_domain_id asc, name asc'

    name = fields.Char(translate=True)
    magic_domain_id = fields.Many2one(
        'wtow.magic', string="Domain",
        ondelete='cascade', required=True,
    )
    category = fields.Selection(
        [
            ('enchantment', "Enchantment"),
            ('hex', "Hex"),
            ('conveyance', "Conveyance"),
            ('missile', "Magic Missile"),
            ('vortex', "Magical Vortex"),
            ('assailment', "Assailment"),
        ],
        string="Category", required=True,
    )
    is_signature = fields.Boolean()
    casting_value = fields.Char()
    spell_range = fields.Char()
