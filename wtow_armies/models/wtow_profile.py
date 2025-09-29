from odoo import api, fields, models
from odoo.addons.wtow_armies.tools.wtow_types import get_wtow_unit_socles_select
from odoo.tools.translate import _


class WToWProfile(models.Model):
    _name = 'wtow.profile'
    _description = "Profile"
    _order = 'faction_id asc, id asc'

    name = fields.Char(translate=True)
    # faction
    faction_id = fields.Many2one(
        'wtow.faction', string="Faction",
        ondelete="cascade", required=True,
    )
    unit_category_id = fields.Many2one(
        'wtow.unit.category', string="Category",
        ondelete='restrict', required=True,
        compute='_compute_unit_category_id', precompute=True, readonly=False, store=True,
    )
    is_character = fields.Boolean("Character")
    is_named_character = fields.Boolean("Named Character")
    is_magician = fields.Boolean("Magician", compute='_compute_is_magician', search='_search_is_magician')
    magic_level = fields.Char()
    magic_domain_ids = fields.Many2many(
        'wtow.magic', string="Domains",
    )
    socle = fields.Selection(
        selection=get_wtow_unit_socles_select,
        ondelete='restrict', required=True,
        compute='_compute_socle', readonly=False, precompute=True, store=True,
    )
    # unit link
    parent_id = fields.Many2one('wtow.profile', string="Based On")
    unit_usage_key = fields.Selection(
        [
            ('cha_add', "Additional Character"),
            ('cha_hidden', "Hidden Character"),
            ('cha_replace', "Replace Character"),
            ('crew', "Crew"),
            ('com_champ', "Champion"),
            ('mount', "Mount"),
        ],
    )
    is_option = fields.Boolean(
        compute='_compute_options', search='_search_is_option',
        string="Used as option",
    )
    is_opt_champion = fields.Boolean(
        compute='_compute_options', search='_search_is_opt_champion',
        string="Champion",
    )
    is_opt_character = fields.Boolean(
        compute='_compute_options', search='_search_is_opt_character',
        string="Additional Character",
    )
    is_opt_crew = fields.Boolean(
        compute='_compute_options', search='_search_is_opt_crew',
        string="Crew",
    )
    is_opt_mount = fields.Boolean(
        compute='_compute_options', search='_search_is_opt_mount',
        string="Mount",
    )
    cost = fields.Integer()
    # skills
    skill_m = fields.Char("Movement", compute='_compute_skill_m', readonly=False, store=True)
    skill_wq = fields.Char("Weapon Skill", compute='_compute_skill_wq', readonly=False, store=True)
    skill_bs = fields.Char("Ballistic Skill", compute='_compute_skill_bs', readonly=False, store=True)
    skill_s = fields.Char("Strength", compute='_compute_skill_s', readonly=False, store=True)
    skill_t = fields.Char("Toughness", compute='_compute_skill_t', readonly=False, store=True)
    skill_w = fields.Char("Wounds", compute='_compute_skill_w', readonly=False, store=True)
    skill_i = fields.Char("Initiative", compute='_compute_skill_i', readonly=False, store=True)
    skill_a = fields.Char("Attacks", compute='_compute_skill_a', readonly=False, store=True)
    skill_ld = fields.Char("Leadership", compute='_compute_skill_ld', readonly=False, store=True)
    skill_char = fields.Char("Skills", compute='_compute_skill_char')
    # rules
    rule_ids = fields.Many2many(
        'wtow.rule', string='Rules',
        compute='_compute_rule_ids', readonly=False, store=True,
    )

    @api.depends('name')
    def _compute_display_name(self):
        for profile in self:
            if profile.is_opt_champion:
                profile.display_name = _("%(name)s (Champion)", name=profile.name)
            else:
                profile.display_name = f'{profile.name}'

    @api.depends('parent_id')
    def _compute_unit_category_id(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.unit_category_id:
                profile.unit_category_id = profile.parent_id.unit_category_id.id

    @api.depends('magic_level')
    def _compute_is_magician(self):
        mag = self.filtered('magic_level')
        (self - mag).is_magician = False
        mag.is_magician = True

    @api.depends('parent_id', 'unit_category_id')
    def _compute_socle(self):
        for profile in self:
            if profile.unit_category_id:
                profile.socle = profile.unit_category_id.default_socle
            if not profile.socle:
                profile.socle = profile.parent_id.socle

    @api.depends('parent_id')
    def _compute_skill_m(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_m:
                profile.skill_m = profile.parent_id.skill_m

    @api.depends('parent_id')
    def _compute_skill_wq(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_wq:
                profile.skill_wq = profile.parent_id.skill_wq

    @api.depends('parent_id')
    def _compute_skill_bs(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_bs:
                profile.skill_bs = profile.parent_id.skill_bs

    @api.depends('parent_id')
    def _compute_skill_s(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_s:
                profile.skill_s = profile.parent_id.skill_s

    @api.depends('parent_id')
    def _compute_skill_t(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_t:
                profile.skill_t = profile.parent_id.skill_t

    @api.depends('parent_id')
    def _compute_skill_w(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_w:
                profile.skill_w = profile.parent_id.skill_w

    @api.depends('parent_id')
    def _compute_skill_i(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_i:
                profile.skill_i = profile.parent_id.skill_i

    @api.depends('parent_id')
    def _compute_skill_a(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_a:
                profile.skill_a = profile.parent_id.skill_a

    @api.depends('parent_id')
    def _compute_skill_ld(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            if not profile.skill_ld:
                profile.skill_ld = profile.parent_id.skill_ld

    @api.depends('parent_id')
    def _compute_rule_ids(self):
        parented = self.filtered('parent_id')
        for profile in parented:
            profile.rule_ids = [(4, rule.id) for rule in profile.parent_id.rule_ids]

    @api.depends('unit_usage_key')
    def _compute_options(self):
        with_opt = self.filtered('unit_usage_key')
        (self - with_opt).is_option = False
        (self - with_opt).is_opt_champion = False
        (self - with_opt).is_opt_character = False
        (self - with_opt).is_opt_crew = False
        (self - with_opt).is_opt_mount = False
        for profile in with_opt:
            profile.is_option = True
            profile.is_opt_champion = profile.unit_usage_key == 'com_champ'
            profile.is_opt_character = profile.unit_usage_key in ('cha_add', 'cha_hidden', 'cha_replace')
            profile.is_opt_crew = profile.unit_usage_key == 'crew'
            profile.is_opt_mount = profile.unit_usage_key == 'mount'

    def _search_is_option(self, operator, value):
        return [('unit_usage_key', operator, value)]

    def _search_is_opt_champion(self, operator, value):
        if value:
            return [('unit_usage_key', '=', 'com_champ')]
        return [('unit_usage_key', '!=', 'com_champ')]

    def _search_is_opt_character(self, operator, value):
        if value:
            return [('unit_usage_key', 'in', ('cha_add', 'cha_hidden', 'cha_replace'))]
        return [('unit_usage_key', 'not in', ('cha_add', 'cha_hidden', 'cha_replace'))]

    def _search_is_opt_crew(self, operator, value):
        if value:
            return [('unit_usage_key', '=', 'crew')]
        return [('unit_usage_key', '!=', 'crew')]

    def _search_is_opt_mount(self, operator, value):
        if value:
            return [('unit_usage_key', '=', 'mount')]
        return [('unit_usage_key', '!=', 'mount')]

    @api.depends(
        'skill_m', 'skill_wq', 'skill_bs', 'skill_s', 'skill_t', 'skill_w', 'skill_i', 'skill_a', 'skill_ld'
    )
    def _compute_skill_char(self):
        def _str(value):
            return ' / ' if value in ('-1', '-') else str(value)
        fnames = ['skill_m', 'skill_wq', 'skill_bs', 'skill_s', 'skill_t', 'skill_w', 'skill_i', 'skill_a', 'skill_ld']

        for profile in self:
            profile.skill_char = ' · '.join([_str(profile[fname]) for fname in fnames])
