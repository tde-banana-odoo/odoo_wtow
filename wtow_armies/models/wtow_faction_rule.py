from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.translate import _


class WToWFactionRule(models.Model):
    _name = 'wtow.faction.rule'
    _description = "Faction Composition Rule"
    _order = 'faction_set_id asc, slot_id asc, id asc'

    faction_set_id = fields.Many2one(
        'wtow.faction.set', string="Army Composition",
        ondelete='cascade', required=True,
    )
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        related='faction_set_id.faction_id', store=True,
    )
    slot_id = fields.Many2one(
        'wtow.unit.slot', required=True,
    )
    # faction point limit
    faction_pct_min = fields.Integer(string="Min %")
    faction_pct_max = fields.Integer(string="Max %")
    entry_ids = fields.One2many(
        'wtow.faction.rule.entry', 'faction_rule_id',
        string="Units Entries",
    )
    # optional limit
    limit_count = fields.Integer(string="Max Units")
    limit_points = fields.Integer(string="Per Points")
    # UI / helper
    description = fields.Html(compute='_compute_description')

    @api.constrains('faction_pct_max', 'faction_pct_min')
    def _check_rule_validity(self):
        for rule in self:
            if (
                not rule.faction_pct_max and not rule.faction_pct_min and
                not rule.limit_count and not rule.limit_points
            ):
                raise UserError(
                    _("Rule should have at least percentage or limit based rules.")
                )
            if rule.faction_pct_min and rule.faction_pct_max and rule.faction_pct_min > rule.faction_pct_max:
                raise UserError(
                    _("Rule cannot have a minimum percentage higher than maximum.")
                )

    @api.depends('faction_pct_max', 'faction_pct_min', 'slot_id')
    def _compute_display_name(self):
        for rule in self:
            if not rule.slot_id:
                rule.display_name = _("WIP Rule")
                continue
            slot_name = rule.slot_id.display_name
            if rule.faction_pct_min and rule.faction_pct_max:
                name = _(
                    "%(slot_name)s: Between %(min)s%% and %(max)s%%",
                    max=rule.faction_pct_max,
                    min=rule.faction_pct_min,
                    slot_name=slot_name,
                )
            elif rule.faction_pct_max:
                name = _(
                    "%(slot_name)s: Max %(max)s%%",
                    max=rule.faction_pct_max, slot_name=slot_name,
                )
            elif rule.faction_pct_min:
                name = _(
                    "%(slot_name)s: Min %(min)s%%",
                    min=rule.faction_pct_min, slot_name=slot_name,
                )
            else:
                name = _("%(slot_name)s: no limit", slot_name=slot_name)
            rule.display_name = name

    @api.depends('entry_ids', 'faction_pct_max', 'faction_pct_min', 'limit_points', 'slot_id')
    def _compute_description(self):
        for rule in self:
            entries_html_lst = []
            for entry in rule.entry_ids:
                if entry.limit_count:
                    entry_prefix = _("0-%(limit)s", limit=entry.limit_count)
                else:
                    entry_prefix = ""
                if entry.unit_ids:
                    entry_core = ", ".join(entry.mapped('unit_ids.name'))
                else:
                    entry_core = ""
                if entry.limit_points:
                    entry_suffix = _("per %(limit)s points", limit=entry.limit_points)
                elif entry.required_unit_ids:
                    entry_suffix = _(
                        "per chosen %(required_unit_names)s",
                        required_unit_names=", ".join(entry.mapped('required_unit_ids.name')),
                    )
                elif entry.general_unit_ids:
                    entry_suffix = _(
                        "if your General is a %(general_unit_names)s",
                        general_unit_names=", ".join(entry.mapped('general_unit_ids.name')),
                    )
                else:
                    entry_suffix = ""
                entries_html_lst.append(" ".join([entry_prefix, entry_core, entry_suffix]))

            entries_html = ""
            if entries_html_lst:
                entries_html = Markup("<ul>%s</ul>") % (
                    Markup('').join(
                        Markup("<li>%s</li>") % entry
                        for entry in entries_html_lst
                    )
                )

            description_suffix = ""
            if rule.slot_id.name == 'mercenary':
                description_suffix = _("mercenaries")
            elif rule.slot_id.name == "ally":
                description_suffix = _("one single allied army composition")

            description = ''
            if rule.faction_pct_max and rule.faction_pct_min:
                description = _(
                    "Between %(per_min)s%% and %(per_max)s%% of your army's points value must be spent on %(description_suffix)s",
                    description_suffix=description_suffix,
                    per_max=rule.faction_pct_max,
                    per_min=rule.faction_pct_min,
                )
            elif rule.faction_pct_min:
                description = _(
                    "At least %(per)s%% of your army's points value must be spent on %(description_suffix)s",
                    description_suffix=description_suffix,
                    per=rule.faction_pct_min,
                )
            elif rule.faction_pct_max:
                description = _(
                    "Up to %(per)s%% of your army's points value may be spent on %(description_suffix)s",
                    description_suffix=description_suffix,
                    per=rule.faction_pct_max,
                )

            rule.description = description + entries_html
