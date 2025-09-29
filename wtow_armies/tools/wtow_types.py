
# ------------------------------------------------------------
# OPTIONS KEYS
# ------------------------------------------------------------

def get_wtow_options_dict(env):
    return dict(get_wtow_options_tuple(env))


def get_wtow_options_select(model):
    return [
        # command
        ('com_champ', "Champion"),
        ('com_mus', "Musician"),
        ('com_std', "Standard Bearer"),
        # characters
        ('cha_add', "Additional Character"),
        ('cha_hidden', "Hidden Character"),
        ('cha_replace', "Replace Character"),
        # crew
        ('crew_equipment_new', "Equipment (crew)"),
        # equipment
        ('equipment_new', "Equipment"),
        # magic
        ('magic_level', "Magic Level"),
        # mount
        ('mount', "Mount"),
        ('mount_add', "Additional Mount"),
        # magic objects
        ('obj_all', "Magic Object"),
        ('obj_std', "Magic Banner"),
        # unit pimp
        ('unit_rule_new', "New Rule"),
        ('unit_rule_switch', "Rule Switch"),
    ]


def get_wtow_options_tuple(env):
    tr = env._
    return [
        # command
        ('com_champ', tr("Champion")),
        ('com_mus', tr("Musician")),
        ('com_std', tr("Standard Bearer")),
        # characters
        ('cha_add', tr("Additional Character")),
        ('cha_hidden', tr("Hidden Character")),
        ('cha_replace', tr("Replace Character")),
        # crew
        ('crew_equipment_new', tr("Equipment (crew)")),
        # equipment
        ('equipment_new', tr("Equipment")),
        # magic
        ('magic_level', tr("Magic Level")),
        # mount
        ('mount', tr("Mount")),
        ('mount_add', tr("Additional Mount")),
        # magic objects
        ('obj_all', tr("Magic Object")),
        ('obj_std', tr("Magic Banner")),
        # unit pimp
        ('unit_rule_new', tr("New Rule")),
        ('unit_rule_switch', tr("Rule Switch")),
    ]

# ------------------------------------------------------------
# CATEGORIES (infantry, cavalry, ...)
# ------------------------------------------------------------

def get_wtow_unit_categories_dict(env):
    return dict(get_wtow_unit_categories_tuple(env))


def get_wtow_unit_categories_select(model):
    return [
        ('inf', "Regular Infantry"),
        ('inf_mons', "Monstrous Infantry"),
        ('inf_heavy', "Heavy Infantry"),
        ('inf_swarm', "Swarm"),
        ('cav_beast', "War Beasts"),
        ('cav_light', "Light Cavalry"),
        ('cav_heavy', "Heavy Cavalry"),
        ('cav_mons', "Monstrous Cavalry"),
        ('cha_light', "Light Chariot"),
        ('cha_heavy', "Heavy Chariot"),
        ('mons', "Monstrous Creature"),
        ('mons_heavy', "Behemoth"),
        ('warmachine', "Machine de guerre"),
        ('mount', "Mount"),
    ]


def get_wtow_unit_categories_tuple(env):
    tr = env._
    return [
        ('inf', tr("Regular Infantry")),
        ('inf_mons', tr("Monstrous Infantry")),
        ('inf_heavy', tr("Heavy Infantry")),
        ('inf_swarm', tr("Swarm")),
        ('cav_beast', tr("War Beasts")),
        ('cav_light', tr("Light Cavalry")),
        ('cav_heavy', tr("Heavy Cavalry")),
        ('cav_mons', tr("Monstrous Cavalry")),
        ('cha_light', tr("Light Chariot")),
        ('cha_heavy', tr("Heavy Chariot")),
        ('mons', tr("Monstrous Creature")),
        ('mons_heavy', tr("Behemoth")),
        ('warmachine', tr("Machine de guerre")),
        ('mount', tr("Mount")),
    ]

# ------------------------------------------------------------
# SLOTS (character, base, special, ...)
# ------------------------------------------------------------


def get_wtow_unit_slots_dict(env):
    return dict(get_wtow_unit_slots_tuple(env))


def get_wtow_unit_slots_select(model):
    return [
        ('character', "Character"),
        ('base', "Base Unit"),
        ('special', "Special Unit"),
        ('rare', "Rare Unit"),
        ('mercenary', "Mercenary"),
        ('ally', "Allied"),
        ('other', "Other"),
    ]


def get_wtow_unit_slots_tuple(env):
    tr = env._
    return [
        ('character', tr("Character")),
        ('base', tr("Base Unit")),
        ('special', tr("Special Unit")),
        ('rare', tr("Rare Unit")),
        ('mercenary', tr("Mercenary")),
        ('ally', tr("Allied")),
        ('other', tr("Other")),
    ]

# ------------------------------------------------------------
# SOCLES
# ------------------------------------------------------------


def get_wtow_unit_socles_dict(env):
    return dict(get_wtow_unit_socles_tuple(env))


def get_wtow_unit_socles_select(model):
    return [
        # infantry
        ('i_25', '25 * 25'),
        ('i_30', '30 * 30'),
        # cavalry
        ('c_25', '25 * 50'),
        ('c_30', '30 * 60'),
        # squares
        ('sq_40', '40 * 40'),
        ('sq_50', '50 * 50'),
        # monsters / war machines
        ('m_50_75', '50 * 75'),
        ('m_50', '50 * 100'),
        ('m_60', '60 * 100'),
        ('m_75', '75 * 100'),
        ('m_100', '100 * 150'),
    ]


def get_wtow_unit_socles_tuple(env):
    tr = env._
    return [
        # infantry
        ('i_25', tr('25 * 25')),
        ('i_30', tr('30 * 30')),
        # cavalry
        ('c_25', tr('25 * 50')),
        ('c_30', tr('30 * 60')),
        # monstrous infantry
        ('sq_40', tr('40 * 40')),
        ('sq_50', tr('50 * 50')),
        # monsters / war machines
        ('m_50_75', tr('50 * 75')),
        ('m_50', tr('50 * 100')),
        ('m_60', tr('60 * 100')),
        ('m_75', tr('75 * 100')),
        ('m_100', tr('100 * 150')),
    ]

# ------------------------------------------------------------
# EQUIPMENT KEYS
# ------------------------------------------------------------


def get_wtow_equipment_keys_select(model):
    return [
        # armor
        ('arm_light', "Light Armor"),
        ('arm_heavy', "Heavy Armor"),
        ('arm_full', "Plate Armor"),
        ('arm_shield', "Shield"),
        # weapons
        ('wea_add', "Additional Weapon"),
        ('wea_bow_long', "Long Bow"),
        ('wea_bow_short', "Short Bow"),
        ('wea_bow_war', "War Bow"),
        ('wea_crossbow', "Crossbow"),
        ('wea_great', "Great Weapon"),
        ('wea_jav', "Javelin"),
        ('wea_lance', "Lance"),
        ('wea_spear_inf', "Spear (Infantry)"),
        ('wea_spear_cav', "Spear (Cavalry)"),
    ]


# ------------------------------------------------------------
# EQUIPMENT TYPES (weapon, standard, ...)
# ------------------------------------------------------------


def get_wtow_equipment_types_dict(env):
    return dict(get_wtow_equipment_types_tuple(env))


def get_wtow_equipment_types_order():
    return {
        'weapon': 1,
        'armor': 2,
        'standard': 3,
        'enchanted': 4,
        'talisman': 5,
        'arcane': 6,
    }


def get_wtow_equipment_types_select(model):
    return [
        ('weapon', "Weapon"),
        ('armor', "Armor"),
        ('standard', "Standard"),
        ('talisman', "Talisman"),
        ('enchanted', "Enchanted Item"),
        ('arcane', "Arcane Item"),
    ]


def get_wtow_equipment_types_tuple(env):
    tr = env._
    return [
        ('weapon', tr("Weapon")),
        ('armor', tr("Armor")),
        ('standard', tr("Standard")),
        ('talisman', tr("Talisman")),
        ('enchanted', tr("Enchanted Item")),
        ('arcane', tr("Arcane Item")),
    ]
