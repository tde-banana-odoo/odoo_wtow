import uuid

from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import get_wtow_unit_slots_dict
from odoo.tools.translate import _


class WToWList(models.Model):
    _name = 'wtow.list'
    _description = "Army List"
    _order = 'create_date desc, id desc'

    def _default_access_token(self):
        return uuid.uuid4().hex

    name = fields.Char(required=True)
    active = fields.Boolean(default=True)
    faction_set_id = fields.Many2one(
        'wtow.faction.set', string="Faction Composition",
        required=True, ondelete='cascade',
    )
    faction_id = fields.Many2one(
        'wtow.faction',
        related='faction_set_id.faction_id', store=True,
    )
    cost_max = fields.Integer("Points", default=1500)
    owner_id = fields.Many2one('res.users', "Owner", default=lambda s: s.env.uid)
    rule_ids = fields.Many2many('wtow.faction.rule')
    # composition
    entry_ids = fields.One2many('wtow.list.entry', 'list_id')
    entry_character_ids = fields.One2many(
        'wtow.list.entry', 'list_id',
        domain=[('unit_slot_id.name', '=', 'character')],
    )
    character_cost = fields.Integer(compute='_compute_cost')
    entry_base_ids = fields.One2many(
        'wtow.list.entry', 'list_id',
        domain=[('unit_slot_id.name', '=', 'base')],
    )
    base_cost = fields.Integer(compute='_compute_cost')
    entry_special_ids = fields.One2many(
        'wtow.list.entry', 'list_id',
        domain=[('unit_slot_id.name', '=', 'speslot_icial')],
    )
    special_cost = fields.Integer(compute='_compute_cost')
    entry_rare_ids = fields.One2many(
        'wtow.list.entry', 'list_id',
        domain=[('unit_slot_id.name', '=', 'rare')],
    )
    rare_cost = fields.Integer(compute='_compute_cost')
    cost = fields.Integer(compute='_compute_cost')
    # building helpers
    set_rule_description = fields.Html(related='faction_set_id.set_rule_description')
    slots_info_json = fields.Json(
        compute='_compute_slots_info_json',
    )
    warning_json = fields.Json(
        compute='_compute_warning_json',
    )
    # access
    access_token = fields.Char("Access Token", default=_default_access_token)
    privacy = fields.Selection(
        [
            ('public', 'Public'),
            ('private', 'Private'),
        ], string="Privacy",
        required=True, default='public',
    )
    favorite_ids = fields.Many2many('res.users')

    @api.depends('entry_ids')
    def _compute_cost(self):
        for army_list in self:
            army_list.cost = sum(
                entry.cost
                for entry in army_list.entry_ids
            )
            army_list.character_cost = sum(
                entry.cost
                for entry in army_list.entry_character_ids
            )
            army_list.base_cost = sum(
                entry.cost
                for entry in army_list.entry_base_ids
            )
            army_list.special_cost = sum(
                entry.cost
                for entry in army_list.entry_special_ids
            )
            army_list.rare_cost = sum(
                entry.cost
                for entry in army_list.entry_rare_ids
            )

    @api.depends('entry_ids', 'faction_set_id', 'name')
    def _compute_slots_info_json(self):
        for army_list in self:
            slots_info = army_list._fetch_slots_list_info()
            army_list.slots_info_json = slots_info

    @api.depends('slots_info_json')
    def _compute_warning_json(self):
        for army_list in self:
            warnings = army_list._check_faction_set_rules()
            army_list.warning_json = warnings

    def _fetch_slots_list_info(self):
        self.ensure_one()
        slots_info = {}
        for slot, rules in self.faction_set_id.set_rule_ids.grouped('slot_id').items():
            slot_key = slot.id
            slot_info = slots_info.setdefault(slot_key, {})
            slot_info['slot_name'] = get_wtow_unit_slots_dict(slot.env).get(slot.name, _("Unknown Slot"))
            slot_info['slot_select'] = slot.name

            slot_rule = rules
            cost_min = slot_rule.faction_pct_min * self.cost_max / 100
            cost_max = slot_rule.faction_pct_max * self.cost_max / 100
            slot_info['cost_min'] = cost_min
            slot_info['cost_max'] = cost_max
            current_cost = sum(
                entry.cost
                for entry in self.entry_ids
                if entry.unit_slot_id == slot
            )
            slot_info['current_cost'] = current_cost

            entries = []
            for entry in slot_rule.entry_ids:
                entries.append({
                    'unit_ids': entry.unit_ids.ids,
                })
            slot_info['entries'] = entries
            slot_info['unit_ids_all'] = slot_rule.entry_ids.unit_ids.ids

            # for rule in rules:
            #     # check minimal requirements
            #     cost_min = rules.faction_pct_min * self.cost_max / 100
            #     cost_max = rules.faction_pct_max * self.cost_max / 100
            #     if cost_min or cost_max:
            #         current_cost = sum(
            #             entry.cost
            #             for entry in self.entry_ids
            #             if entry.unit_slot_id == slot
            #         )
            #         if cost_min and current_cost < cost_min:
            #             slot_warnings.append(
            #                 {'error': 'cost_min'}
            #             )
            #         if cost_max and current_cost > cost_max:
            #             slot_warnings.append(
            #                 {'error': 'cost_max'}
            #             )

        return slots_info

    def _check_faction_set_rules(self):
        self.ensure_one()
        warnings = {}
        for slot, rules in self.faction_set_id.set_rule_ids.grouped('slot_id').items():
            slot_key = slot.id
            slot_warnings = warnings.setdefault(slot_key, [])
            for rule in rules:
                # check minimal requirements
                cost_min = rules.faction_pct_min * self.cost_max / 100
                cost_max = rules.faction_pct_max * self.cost_max / 100
                if cost_min or cost_max:
                    current_cost = sum(
                        entry.cost
                        for entry in self.entry_ids
                        if entry.unit_slot_id == slot
                    )
                    if cost_min and current_cost < cost_min:
                        slot_warnings.append(
                            {'error': 'cost_min'}
                        )
                    if cost_max and current_cost > cost_max:
                        slot_warnings.append(
                            {'error': 'cost_max'}
                        )

            warnings[slot_key] = slot_warnings
        return warnings
