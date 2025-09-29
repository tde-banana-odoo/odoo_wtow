from odoo import fields, models


class WToWSource(models.Model):
    _name = 'wtow.source'
    _description = "Source"
    _order = 'name asc'

    name = fields.Char(translate=True)

    def _get_default_source(self, faction=None, faction_id=False, faction_set=None, faction_set_id=False):
        found_faction = faction or self.env['wtow.faction']
        if not found_faction and faction_set:
            found_faction = faction_set.faction_id
        if not found_faction and faction_set_id:
            faction_set = self.env['wtow.faction.set'].browse(faction_set_id)
            found_faction = faction_set.faction_id
        if not found_faction and faction_id:
            found_faction = self.env['wtow.faction'].browse(faction_id)
        if found_faction:
            return found_faction.source_id
        return self.env.ref('wtow_armies.wtow_source_brb')
