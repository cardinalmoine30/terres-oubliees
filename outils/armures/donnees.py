"""Les 17 sets d'armures des Terres Oubliées (doit correspondre à items/Armures.java).

Chaque set : noms des pièces (FR, EN), recette (métal M + emblème E) et apparence (volumes et matières)
utilisée pour le modèle 3D GeckoLib, sa texture et les icônes."""

# Pièces : (type, préfixe d'identifiant)
PIECES = [("casque", "helmet"), ("plastron", "chestplate"), ("jambieres", "leggings"), ("bottes", "boots")]

# Motifs de fabrication : M = matière principale, E = emblème (ingrédient propre au set)
MOTIFS = {
    "casque": ["MEM", "M M"],
    "plastron": ["M M", "MEM", "MMM"],
    "jambieres": ["MEM", "M M", "M M"],
    "bottes": ["E E", "M M"],
}
MOTIFS_SIMPLES = {
    "casque": ["MMM", "M M"],
    "plastron": ["M M", "MMM", "MMM"],
    "jambieres": ["MMM", "M M", "M M"],
    "bottes": ["M M", "M M"],
}

T = "terresoubliees:"

# Apparence : métal (plaques), accent (garnitures), tissu, fourrure, lueur (motifs lumineux),
# options de volume : cimier, cornes, capuche, cape, epaulieres (rondes, pointues, fourrure, aucune),
# col (fourrure), jupe (tassettes), motif (filigrane, runes, lave, feuilles, mousse, sable, coquillages, veines, croix…)
SETS = {
    "mithril": {
        "fr": "Mithril", "de": "de mithril", "en": "Mithril", "groupe": "metal",
        "recette": (T + "lingot_mithril", None),
        "metal": "#aebdd2", "accent": "#d9c27a", "tissu": "#3c4a66", "epaulieres": "rondes", "cimier": True,
        "motif": "filigrane", "jupe": True,
    },
    "adamantite": {
        "fr": "Adamantite", "de": "d'adamantite", "en": "Adamantite", "groupe": "metal",
        "recette": (T + "lingot_adamantite", None),
        "metal": "#7e2626", "accent": "#2a2424", "tissu": "#3a1616", "epaulieres": "pointues", "cornes": True,
        "motif": "aretes", "jupe": True, "cape": "#7a1c1c",
    },
    "glaciaire": {
        "fr": "Glaciaire", "de": "glaciaire", "en": "Glacial", "groupe": "regionale",
        "recette": (T + "lingot_fer_gele", None),
        "metal": "#8fb2cf", "accent": "#e8f2f8", "tissu": "#2e4a6a", "fourrure": "#eef1f2",
        "epaulieres": "fourrure", "col": True, "motif": "givre",
    },
    "volcanique": {
        "fr": "Volcanique", "de": "volcanique", "en": "Volcanic", "groupe": "regionale",
        "recette": (T + "lingot_fer_volcanique", None),
        "metal": "#2e2422", "accent": "#5a2a1a", "lueur": "#ff6a1a", "roche": "#3a302c", "epaulieres": "pointues", "cornes": True,
        "motif": "lave",
    },
    "forestiere": {
        "fr": "Forestière", "de": "forestière", "en": "Sylvan", "groupe": "regionale",
        "recette": (T + "lingot_bronze", "#minecraft:leaves"),
        "metal": "#6e5a3a", "accent": "#a07a3a", "tissu": "#3e5a2a", "feuillage": "#4e7a2e",
        "epaulieres": "feuilles", "capuche": True, "motif": "feuilles",
    },
    "marecageuse": {
        "fr": "Marécageuse", "de": "marécageuse", "en": "Marsh", "groupe": "regionale",
        "recette": (T + "lingot_bronze", "minecraft:slime_ball"),
        "metal": "#4e4a36", "accent": "#6a5a34", "tissu": "#3a3a26", "feuillage": "#5a6e2e", "cuir": "#4a3e2a",
        "epaulieres": "mousse", "motif": "mousse",
    },
    "desertique": {
        "fr": "Désertique", "de": "désertique", "en": "Desert", "groupe": "regionale",
        "recette": (T + "lingot_bronze", "minecraft:rabbit_hide"),
        "metal": "#c9a870", "accent": "#b08a3a", "tissu": "#e2d2a8", "tissu2": "#9a3e2a", "fourrure": "#d8c29a",
        "epaulieres": "rondes", "capuche": True, "motif": "sable",
    },
    "cotiere": {
        "fr": "Côtière", "de": "côtière", "en": "Coastal", "groupe": "regionale",
        "recette": (T + "lingot_acier", "minecraft:prismarine_shard"),
        "metal": "#3a5a96", "accent": "#e0d8c4", "tissu": "#1e3460", "fourrure": "#e8ecf0",
        "epaulieres": "coquilles", "cimier": True, "motif": "vagues",
    },
    "corrompue": {
        "fr": "Corrompue", "de": "corrompue", "en": "Corrupted", "groupe": "regionale",
        "recette": (T + "lingot_nocturnite", None),
        "metal": "#2a2236", "accent": "#3e2a52", "lueur": "#b45cff", "cape": "#241a30", "epaulieres": "pointues",
        "motif": "veines", "cornes": True,
    },
    "runique": {
        "fr": "Runique", "de": "runique", "en": "Runic", "groupe": "avancee",
        "recette": (T + "lingot_mithril", T + "eclat_d_ether"),
        "metal": "#2c2438", "accent": "#8a74b8", "tissu": "#2a2238", "cape": "#3a2a5a", "lueur": "#c070ff",
        "epaulieres": "rondes", "cimier": True,
        "motif": "runes", "jupe": True,
    },
    "sacree": {
        "fr": "Sacrée", "de": "sacrée", "en": "Sacred", "groupe": "avancee",
        "recette": (T + "lingot_mithril", "minecraft:glowstone_dust"),
        "metal": "#e6e0d0", "accent": "#d2a83c", "tissu": "#f2ecdc", "lueur": "#fff0b0",
        "epaulieres": "ailes", "cimier": True, "motif": "croix", "cape": "#efe6cc", "jupe": True,
    },
    "ancienne": {
        "fr": "Ancienne", "de": "ancienne", "en": "Ancient", "groupe": "avancee",
        "recette": (T + "lingot_adamantite", "minecraft:echo_shard"),
        "metal": "#22343a", "accent": "#4a6a6e", "lueur": "#38e0d0", "epaulieres": "pointues", "cornes": True,
        "motif": "circuits", "jupe": True,
    },
    "ultime": {
        "fr": "Ultime", "de": "ultime", "en": "Ultimate", "groupe": "avancee",
        "recette": (T + "lingot_adamantite", "minecraft:nether_star"),
        "metal": "#1e1a1c", "accent": "#b88a2a", "lueur": "#ff3a2a", "epaulieres": "pointues", "cornes": True,
        "motif": "aretes", "cape": "#8a1414", "jupe": True,
    },
    "garde_royale": {
        "fr": "Garde royale", "de": "de la garde royale", "en": "Royal Guard", "groupe": "speciale",
        "recette": (T + "lingot_acier", "minecraft:gold_ingot"),
        "metal": "#2a3e78", "accent": "#d4aa42", "tissu": "#22346a", "epaulieres": "rondes", "cimier": True,
        "motif": "blason", "cape": "#1e2e62", "tabard": True,
    },
    "explorateur": {
        "fr": "Explorateur", "de": "d'explorateur", "en": "Explorer", "groupe": "speciale",
        "recette": ("minecraft:leather", "minecraft:compass"),
        "metal": "#6a4a2e", "accent": "#a08050", "tissu": "#3e5a32", "capuche": True, "epaulieres": "aucune",
        "motif": "sangles", "cape": "#3a5430",
    },
    "sorcier": {
        "fr": "Sorcier", "de": "de sorcier", "en": "Wizard", "groupe": "speciale",
        "recette": ("minecraft:purple_wool", T + "eclat_d_ether"),
        "metal": "#4a2a7a", "accent": "#d6b84a", "tissu": "#4e2a86", "lueur": "#c49cff", "capuche": True,
        "epaulieres": "aucune", "motif": "etoiles", "robe": True,
    },
    "tempete": {
        "fr": "Tempête", "de": "de la tempête", "en": "Storm", "groupe": "speciale",
        "recette": (T + "lingot_acier", "minecraft:breeze_rod"),
        "metal": "#2a2e36", "accent": "#9ab4cc", "fourrure": "#dfe4e8", "lueur": "#9ad6ff", "cape": "#30343c",
        "epaulieres": "fourrure", "col": True, "motif": "eclairs", "cornes": False, "cimier": True,
    },
}

# Noms des pièces (FR, EN) : certains sets ont leurs propres mots
NOMS_PIECES = {
    "defaut": {"casque": ("Casque", "Helmet"), "plastron": ("Plastron", "Chestplate"),
               "jambieres": ("Jambières", "Leggings"), "bottes": ("Bottes", "Boots")},
    "explorateur": {"casque": ("Capuche", "Hood"), "plastron": ("Veste", "Jacket"),
                    "jambieres": ("Pantalon", "Trousers"), "bottes": ("Bottes", "Boots")},
    "sorcier": {"casque": ("Chapeau", "Hat"), "plastron": ("Robe", "Robe"),
                "jambieres": ("Chausses", "Hose"), "bottes": ("Souliers", "Shoes")},
}

# Bonus du set complet (texte des infobulles et du guide ; les effets sont dans BonusArmures.java)
BONUS = {
    "mithril": ("Légèreté : vitesse", "Lightness: speed"),
    "adamantite": ("Inébranlable : résistance", "Unshakable: resistance"),
    "glaciaire": ("Insensible au gel", "Immune to freezing"),
    "volcanique": ("Résistance au feu", "Fire resistance"),
    "forestiere": ("Sève : régénération lente", "Sap: slow regeneration"),
    "marecageuse": ("Immunisé contre le poison", "Immune to poison"),
    "desertique": ("Immunisé contre la faim", "Immune to hunger"),
    "cotiere": ("Respiration aquatique", "Water breathing"),
    "corrompue": ("Vision nocturne", "Night vision"),
    "runique": ("Force", "Strength"),
    "sacree": ("Régénération", "Regeneration"),
    "ancienne": ("Vision nocturne, insensible aux ténèbres", "Night vision, immune to darkness"),
    "ultime": ("Force, résistance et résistance au feu", "Strength, resistance and fire resistance"),
    "garde_royale": ("Héros du village", "Hero of the village"),
    "explorateur": ("Vitesse et saut", "Speed and jump boost"),
    "sorcier": ("Chute lente", "Slow falling"),
    "tempete": ("Vitesse II", "Speed II"),
}
