package fr.terresoubliees.production;

import fr.terresoubliees.technology.Recherche;
import fr.terresoubliees.village.EntiteFondation;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Ateliers du village : ils transforment ce qui est rangé dans le stockage (le coffre collé à la pierre de
 * fondation) chaque fois qu'un habitant y dépose sa récolte ou y prend son repas.
 * <ul>
 *   <li>Boulangerie (effet « four ») : 3 blés donnent 1 pain.</li>
 *   <li>Scierie (effet « scierie ») : les bûches sont sciées en planches (1 → 4), jusqu'à 64 planches de chaque
 *   bois, au plus 8 bûches à la fois, pour que le maçon ne manque jamais de planches.</li>
 * </ul>
 */
public final class Production {
    public static final int BLE_PAR_PAIN = 3;
    public static final int PLANCHES_MAX = 64;
    public static final int BUCHES_PAR_FOURNEE = 8;

    private Production() {}

    /** Fait tourner les ateliers du village ; renvoie le nombre d'objets produits. */
    public static int produire(ServerLevel niveau, EntiteFondation f) {
        if (f == null) {
            return 0;
        }
        Container stockage = Stockage.autour(niveau, f.getBlockPos());
        if (stockage == null) {
            return 0;
        }
        int produit = 0;
        if (f.effet("four") > 0) {
            produit += cuire(stockage, BLE_PAR_PAIN);
        }
        if (f.effet("scierie") > 0) {
            produit += scier(stockage, 4, BUCHES_PAR_FOURNEE, PLANCHES_MAX);
        }
        return produit;
    }

    /**
     * Travail d'un artisan dans son atelier, plus rentable que l'atelier seul : le boulanger fait 1 pain avec 2 blés (1 à partir
     * du niveau 2 de la boulangerie),
     * le scieur tire 5 planches d'une bûche, par lots de 16 bûches, jusqu'à 128 planches de chaque bois.
     * Renvoie le nombre d'objets produits (0 si le village n'a pas l'atelier du métier).
     */
    public static int artisan(ServerLevel niveau, EntiteFondation f, fr.terresoubliees.citizens.Metier metier) {
        if (f == null) {
            return 0;
        }
        Container stockage = Stockage.autour(niveau, f.getBlockPos());
        if (stockage == null) {
            return 0;
        }
        int m = Math.max(1, f.niveauEffet(switch (metier) {
            case BOULANGER -> "four";
            case SCIEUR -> "scierie";
            case MINEUR -> "mine";
            case FORGERON -> "atelier";
            case CHASSEUR -> "chasse";
            default -> "aucun";
        }));
        return switch (metier) {
            case BOULANGER -> f.effet("four") > 0 ? cuire(stockage, m >= 2 ? 1 : 2) : 0;
            case SCIEUR -> f.effet("scierie") > 0 ? scier(stockage, 5, 16 * m, 128 * m) : 0;
            case MINEUR -> f.effet("mine") > 0 ? miner(niveau, stockage, m, f.aRecherche(Recherche.EXTRACTION) ? 2 : 1) : 0;
            case FORGERON -> f.effet("atelier") > 0 ? forger(niveau, f, stockage, m) : 0;
            case CHASSEUR -> f.effet("chasse") > 0 ? chasser(niveau, stockage, m) : 0;
            default -> 0;
        };
    }

    // ------------------------------------------------------------------ mine, forge, chasse

    /** Plafond de pierres rangées par le mineur, pour ne pas remplir le coffre. */
    public static final int PIERRES_MAX = 192;

    /**
     * Tournée du mineur : des pierres (8 par niveau de la mine, jusqu'à {@link #PIERRES_MAX}), du charbon et un
     * minerai brut tiré au sort (fer, cuivre, étain, argent, or). L'extraction profonde double charbon et minerai.
     */
    private static int miner(ServerLevel niveau, Container c, int m, int x) {
        var hasard = niveau.getRandom();
        int faits = 0;
        int pierres = Math.min(8 * m, PIERRES_MAX - Stockage.compter(c, p -> p.is(Items.COBBLESTONE)));
        if (pierres > 0 && Stockage.inserer(c, new ItemStack(Items.COBBLESTONE, pierres)).isEmpty()) {
            faits += pierres;
        }
        int charbon = (1 + hasard.nextInt(2)) * m * x;
        if (Stockage.inserer(c, new ItemStack(Items.COAL, charbon)).isEmpty()) {
            faits += charbon;
        }
        int t = hasard.nextInt(100);
        Item minerai = t < 45 ? Items.RAW_IRON : t < 65 ? Items.RAW_COPPER : t < 85 ? objet("etain_brut", Items.RAW_COPPER)
                : t < 95 ? objet("argent_brut", Items.RAW_IRON) : Items.RAW_GOLD;
        int n = m * x;
        if (Stockage.inserer(c, new ItemStack(minerai, n)).isEmpty()) {
            faits += n;
        }
        c.setChanged();
        return faits;
    }

    /** Minerai brut → lingot pour la forge du village. */
    public static Item lingotDe(ItemStack brut) {
        if (brut.is(Items.RAW_IRON)) {
            return Items.IRON_INGOT;
        }
        if (brut.is(Items.RAW_COPPER)) {
            return Items.COPPER_INGOT;
        }
        if (brut.is(Items.RAW_GOLD)) {
            return Items.GOLD_INGOT;
        }
        if (brut.is(objet("etain_brut", Items.AIR))) {
            return objet("lingot_etain", null);
        }
        if (brut.is(objet("argent_brut", Items.AIR))) {
            return objet("lingot_argent", null);
        }
        return null;
    }

    /** Lingots de fer pour équiper un garde (cotte de mailles et casque de fer). */
    public static final int FER_PAR_GARDE = 10;

    /**
     * Tournée du forgeron : il fond le minerai brut du coffre en lingots (un charbon pour 4 minerais, 8 avec la
     * métallurgie), au plus 8 minerais par niveau de forge. Avec la forge spécialisée, il équipe aussi un garde sans
     * armure d'une cotte de mailles et d'un casque de fer ({@link #FER_PAR_GARDE} lingots de fer).
     */
    private static int forger(ServerLevel niveau, EntiteFondation f, Container c, int m) {
        int parCharbon = f.aRecherche(Recherche.METALLURGIE) ? 8 : 4;
        int faits = 0;
        int credit = 0;
        for (int i = 0; i < c.getContainerSize() && faits < 8 * m; i++) {
            ItemStack pile = c.getItem(i);
            Item lingot = pile.isEmpty() ? null : lingotDe(pile);
            while (lingot != null && !pile.isEmpty() && faits < 8 * m) {
                if (credit == 0) {
                    if (Stockage.prendre(c, p -> p.is(net.minecraft.tags.ItemTags.COALS), 1).isEmpty()) {
                        c.setChanged();
                        return faits + equiper(niveau, f, c);
                    }
                    credit = parCharbon;
                }
                ItemStack reste = Stockage.inserer(c, new ItemStack(lingot));
                if (!reste.isEmpty()) {
                    c.setChanged();
                    return faits;
                }
                pile.shrink(1);
                credit--;
                faits++;
            }
        }
        c.setChanged();
        return faits + equiper(niveau, f, c);
    }

    private static int equiper(ServerLevel niveau, EntiteFondation f, Container c) {
        if (!f.aRecherche(Recherche.FORGE_SPECIALISEE)) {
            return 0;
        }
        for (fr.terresoubliees.citizens.Habitant h : f.habitants(niveau)) {
            if (h.metier() == fr.terresoubliees.citizens.Metier.GARDE
                    && h.getItemBySlot(net.minecraft.world.entity.EquipmentSlot.CHEST).isEmpty()
                    && Stockage.compter(c, p -> p.is(Items.IRON_INGOT)) >= FER_PAR_GARDE) {
                Stockage.prendre(c, p -> p.is(Items.IRON_INGOT), FER_PAR_GARDE);
                h.setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, new ItemStack(Items.CHAINMAIL_CHESTPLATE));
                h.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new ItemStack(Items.IRON_HELMET));
                h.setDropChance(net.minecraft.world.entity.EquipmentSlot.CHEST, 0.0F);
                h.setDropChance(net.minecraft.world.entity.EquipmentSlot.HEAD, 0.0F);
                c.setChanged();
                return 1;
            }
        }
        return 0;
    }

    /** Plafond de venaison rangée par le chasseur. */
    public static final int VENAISON_MAX = 64;

    /** Tournée du chasseur : venaison, et parfois cuir, plumes, fourrure ou défense, multipliés par le niveau de la cabane. */
    private static int chasser(ServerLevel niveau, Container c, int m) {
        var hasard = niveau.getRandom();
        Item venaison = objet("venaison_crue", Items.BEEF);
        int faits = 0;
        int n = Math.min((1 + hasard.nextInt(2)) * m, VENAISON_MAX - Stockage.compter(c, p -> p.is(venaison)));
        if (n > 0 && Stockage.inserer(c, new ItemStack(venaison, n)).isEmpty()) {
            faits += n;
        }
        if (hasard.nextBoolean() && Stockage.inserer(c, new ItemStack(Items.LEATHER, m)).isEmpty()) {
            faits += m;
        }
        if (hasard.nextBoolean() && Stockage.inserer(c, new ItemStack(Items.FEATHER, 1 + hasard.nextInt(2))).isEmpty()) {
            faits++;
        }
        if (hasard.nextInt(100) < 12 && Stockage.inserer(c, new ItemStack(objet("fourrure_de_loup", Items.LEATHER))).isEmpty()) {
            faits++;
        }
        if (hasard.nextInt(100) < 8 && Stockage.inserer(c, new ItemStack(objet("defense_de_sanglier", Items.BONE))).isEmpty()) {
            faits++;
        }
        c.setChanged();
        return faits;
    }

    private static Item objet(String chemin, Item sinon) {
        return BuiltInRegistries.ITEM.getOptional(Identifier.fromNamespaceAndPath(fr.terresoubliees.core.TerresOubliees.MODID, chemin))
                .orElse(sinon);
    }

    private static int cuire(Container c, int blesParPain) {
        int pains = Stockage.compter(c, p -> p.is(Items.WHEAT)) / blesParPain;
        int faits = 0;
        for (int i = 0; i < pains; i++) {
            ItemStack reste = Stockage.inserer(c, new ItemStack(Items.BREAD));
            if (!reste.isEmpty()) {
                break; // coffre plein : le blé attend
            }
            Stockage.prendre(c, p -> p.is(Items.WHEAT), blesParPain);
            faits++;
        }
        return faits;
    }

    private static int scier(Container c, int parBuche, int lot, int plafond) {
        int faites = 0;
        int buches = 0;
        for (int i = 0; i < c.getContainerSize() && buches < lot; i++) {
            ItemStack pile = c.getItem(i);
            Item planche = pile.isEmpty() ? null : planchesDe(pile.getItem());
            if (planche == null) {
                continue;
            }
            while (!pile.isEmpty() && buches < lot
                    && Stockage.compter(c, p -> p.is(planche)) + parBuche <= plafond) {
                ItemStack reste = Stockage.inserer(c, new ItemStack(planche, parBuche));
                if (!reste.isEmpty()) {
                    Stockage.prendre(c, p -> p.is(planche), parBuche - reste.getCount()); // coffre plein : on annule
                    return faites;
                }
                pile.shrink(1);
                buches++;
                faites += parBuche;
            }
        }
        if (faites > 0) {
            c.setChanged();
        }
        return faites;
    }

    /** Planches tirées d'une bûche (chêne, sapin, bouleau… écorcée ou non), ou null si ce n'est pas une bûche. */
    public static Item planchesDe(Item buche) {
        Identifier id = BuiltInRegistries.ITEM.getKey(buche);
        String chemin = id.getPath();
        if (!chemin.endsWith("_log") && !chemin.endsWith("_wood")) {
            return null;
        }
        String essence = chemin.replaceFirst("^stripped_", "").replaceFirst("_(log|wood)$", "");
        Identifier planches = Identifier.fromNamespaceAndPath(id.getNamespace(), essence + "_planks");
        return BuiltInRegistries.ITEM.getOptional(planches).orElse(null);
    }
}
