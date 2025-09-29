from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import (
    get_wtow_unit_categories_dict,
    get_wtow_unit_categories_select,
    get_wtow_unit_socles_select,
)
from odoo.tools.translate import _


class WToWUnitCategory(models.Model):
    _name = 'wtow.unit.category'
    _description = "Unit Category"
    _order = 'sequence asc, name asc, id asc'

    name = fields.Selection(
        selection=get_wtow_unit_categories_select,
        required=True,
    )
    sequence = fields.Integer(default=10)
    default_socle = fields.Selection(
        selection=get_wtow_unit_socles_select,
        required=True, default='i_25',
    )
    default_model_unit_strength = fields.Integer(default=1)
    default_rank_bonus_max = fields.Integer()
    default_rank_models = fields.Integer()
    category_rule_ids = fields.Many2many(
        'wtow.rule', string="Rules",
        help="Rules that apply to all units belonging to this category",
    )

    @api.depends('name')
    def _compute_display_name(self):
        categories = get_wtow_unit_categories_dict(self.env)
        for category in self:
            category.display_name = categories.get(category.name, _("Unknown"))
