from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import (
    get_wtow_equipment_types_order,
    get_wtow_equipment_types_select,
)
from odoo.tools.translate import _


class WToWEquipment(models.Model):
    _name = 'wtow.equipment'
    _description = "Equipment"
    _order = 'equipment_sort asc, name asc, id asc'

    name = fields.Char(translate=True)
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        ondelete='cascade', index='btree_not_null',
    )
    source_id = fields.Many2one(
        'wtow.source', string="Source",
        ondelete='restrict', required=True,
        compute='_compute_source_id', precompute=True, readonly=False, store=True,
    )
    equipment_type = fields.Selection(
        selection=get_wtow_equipment_types_select,
        required=True, default='weapon',
    )
    equipment_sort = fields.Integer(compute='_compute_equipment_sort', store=True)
    cost = fields.Integer()
    # profile
    ap = fields.Char(
        compute='_compute_ap', string="Armor Piercing",
        readonly=False, store=True,
    )
    armor = fields.Char(
        compute='_compute_armor', string="Armor",
        readonly=False, store=True,
    )
    range_min = fields.Integer(
        compute='_compute_range_min', string="Range (Min)",
        readonly=False, store=True,
    )
    range_max = fields.Integer(
        compute='_compute_range_max', string="Range (Max)",
        readonly=False, store=True,
    )
    regeneration = fields.Char(
        compute='_compute_regeneration', string="Regeneration",
        readonly=False, store=True,
    )
    strength = fields.Char(
        compute='_compute_strength', string="Strength",
        readonly=False, store=True,
    )
    ward_save = fields.Char(
        compute='_compute_ward_save', string="Ward Save",
        readonly=False, store=True,
    )
    note = fields.Html(compute='_compute_note')
    profile = fields.Text(compute='_compute_profile')
    # rules
    is_combinable = fields.Boolean('Combinable')
    is_common = fields.Boolean('Common')
    is_magic = fields.Boolean('Magical')
    implied_equipment_id = fields.Many2one(
        'wtow.equipment', string="Implied",
        copy=True, ondelete='cascade',
    )
    rule_ids = fields.Many2many(
        'wtow.rule', string="Specific Rules",
        copy=True,
    )
    rule_all_ids = fields.Many2many(
        'wtow.rule', string="All Rules",
        compute='_compute_rule_all_ids',
    )
    # usage
    limited_unit_category_ids = fields.Many2many(
        'wtow.unit.category', string="Limited To", copy=False,
    )
    limited_single_use = fields.Boolean("Single Use")
    unit_ids = fields.Many2many(
        'wtow.unit', string="Used By", copy=False,
    )
    unit_count = fields.Integer(compute='_compute_unit_count')

    @api.depends('faction_id')
    def _compute_source_id(self):
        for equipment in self:
            equipment.source_id = self.env['wtow.source']._get_default_source(
                faction=equipment.faction_id,
            )

    @api.depends('equipment_type')
    def _compute_equipment_sort(self):
        orders = get_wtow_equipment_types_order()
        for equipment in self:
            equipment.equipment_sort = orders.get(equipment.equipment_type, 99)

    @api.depends('implied_equipment_id', 'rule_ids')
    def _compute_ap(self):
        for equipment in self.filtered(lambda e: not e.ap and (e.implied_equipment_id or e.rule_all_ids)):
            if equipment.implied_equipment_id.ap:
                equipment.ap = equipment.implied_equipment_id.ap
            ap_rules = equipment.rule_all_ids.filtered(lambda r: r.equipment_ap)
            if ap_rules:
                equipment.ap = ap_rules[0].equipment_ap

    @api.depends('implied_equipment_id', 'rule_ids')
    def _compute_armor(self):
        for equipment in self.filtered(lambda e: not e.ap and (e.implied_equipment_id or e.rule_all_ids)):
            if equipment.implied_equipment_id.armor:
                equipment.armor = equipment.implied_equipment_id.armor
            armor_rules = equipment.rule_all_ids.filtered(lambda r: r.equipment_armor)
            if armor_rules:
                equipment.armor = armor_rules[0].equipment_armor

    @api.depends('implied_equipment_id')
    def _compute_range_min(self):
        for equipment in self.filtered(lambda e: not e.ap and e.implied_equipment_id):
            if equipment.implied_equipment_id.range_min:
                equipment.range_min = equipment.implied_equipment_id.range_min

    @api.depends('implied_equipment_id')
    def _compute_range_max(self):
        for equipment in self.filtered(lambda e: not e.ap and e.implied_equipment_id):
            if equipment.implied_equipment_id.range_max:
                equipment.range_max = equipment.implied_equipment_id.range_max

    @api.depends('implied_equipment_id', 'rule_ids')
    def _compute_regeneration(self):
        for equipment in self.filtered(lambda e: not e.ap and (e.implied_equipment_id or e.rule_all_ids)):
            if equipment.implied_equipment_id.regeneration:
                equipment.regeneration = equipment.implied_equipment_id.regeneration
            regeneration_rules = equipment.rule_all_ids.filtered(lambda r: r.defense_regeneration)
            if regeneration_rules:
                equipment.regeneration = regeneration_rules[0].defense_regeneration

    @api.depends('implied_equipment_id')
    def _compute_strength(self):
        for equipment in self.filtered(lambda e: not e.ap and e.implied_equipment_id):
            if equipment.implied_equipment_id.strength:
                equipment.strength = equipment.implied_equipment_id.strength

    @api.depends('implied_equipment_id', 'rule_ids')
    def _compute_ward_save(self):
        for equipment in self.filtered(lambda e: not e.ap and (e.implied_equipment_id or e.rule_all_ids)):
            if equipment.implied_equipment_id.ward_save:
                equipment.ward_save = equipment.implied_equipment_id.ward_save
            ward_save_rules = equipment.rule_all_ids.filtered(lambda r: r.defense_ward_save)
            if ward_save_rules:
                equipment.ward_save = ward_save_rules[0].defense_ward_save

    @api.depends('rule_ids')
    def _compute_note(self):
        for equipment in self:
            note_rule = equipment.rule_ids.filtered(lambda r: r.is_note)
            if not note_rule:
                equipment.note = ""
                continue
            equipment.note = note_rule[:1].description

    @api.depends('ap', 'armor', 'range_min', 'range_max', 'regeneration', 'strength', 'ward_save')
    def _compute_profile(self):
        for equipment in self:
            profile_items = []
            if equipment.armor:
                profile_items.append(
                    _("Armor %(armor)s", armor=equipment.armor)
                )
            if equipment.ward_save:
                profile_items.append(
                    _("Ward Save %(save)s", save=equipment.ward_save)
                )
            if equipment.regeneration:
                profile_items.append(
                    _("Regeneration %(regen)s", regen=equipment.regeneration)
                )
            if equipment.equipment_type == 'weapon':
                strength = equipment._display_strength()
                ap = equipment._display_ap()
                if not equipment.range_max:
                    profile_items.append(
                        _("Close: %(strength)s, %(ap)s", strength=strength, ap=ap)
                    )
                else:
                    profile_items.append(_(
                        "Ranged (%(min)s->%(max)s): %(strength)s, %(ap)s",
                        min=equipment.range_min or 0,
                        max=equipment.range_max or '/',
                        strength=strength,
                        ap=ap,
                    ))
            equipment.profile = ', '.join(profile_items)

    @api.depends('rule_ids')
    def _compute_rule_all_ids(self):
        for equipment in self:
            equipment.rule_all_ids = equipment.rule_ids | equipment.rule_ids.implied_rule_ids

    @api.depends('unit_ids')
    def _compute_unit_count(self):
        for equipment in self:
            equipment.unit_count = len(equipment.unit_ids)

    def _display_ap(self):
        return _("AP%(pa)s", pa=self.ap) if self.ap else _("AP/")

    def _display_armor(self):
        return _("Armor %(armor)s", armor=self.armor)

    def _display_range(self):
        return f'{self.range_min or 0}->{self.range_max}'

    def _display_strength(self):
        self.ensure_one()
        if (self.strength or "").startswith(('+', '-')):
            return _("S%(fo)s", fo=self.strength)
        return self.strength or _("S")

    def _get_armor_gain(self, armor_value=None):
        armor_value = armor_value if armor_value is not None else self.armor
        if armor_value.startswith('(+'):
            return int(armor_value.lstrip('(+)').rstrip(')'))
        else:
            return 7 - int(armor_value.rstrip('+'))
