from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import (
    get_wtow_unit_slots_dict,
    get_wtow_unit_slots_select,
)
from odoo.tools.translate import _


class WToWUnitSlot(models.Model):
    _name = 'wtow.unit.slot'
    _description = "Unit Slot"
    _order = 'sequence asc, name asc, id asc'

    name = fields.Selection(
        selection=get_wtow_unit_slots_select,
        required=True, default='base',
    )
    sequence = fields.Integer(default=10)

    @api.depends('name')
    def _compute_display_name(self):
        slots = get_wtow_unit_slots_dict(self.env)
        for slot in self:
            slot.display_name = slots.get(slot.name, _("Unknown"))
