package fr.terresoubliees.production;

import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.village.EntiteFondation;
import java.util.Optional;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.Container;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.trading.ItemCost;
import net.minecraft.world.item.trading.MerchantOffer;
import net.minecraft.world.item.trading.MerchantOffers;

/**
 * Échanges du marchand, liés au coffre du village :
 * <ul>
 *   <li>il <b>vend</b> ce que le village a produit (pain, planches), tant qu'il y en a dans le coffre ;</li>
 *   <li>il <b>achète</b> blé, bûches, fourrures et venaison contre des émeraudes, et range ces marchandises dans le
 *   coffre (le joueur ravitaille ainsi le village) ;</li>
 *   <li>il vend aussi quelques plans de construction.</li>
 * </ul>
 */
public final class Commerce {
    private Commerce() {}

    public static MerchantOffers offres(ServerLevel niveau, EntiteFondation f) {
        MerchantOffers offres = new MerchantOffers();
        Container coffre = f == null ? null : Stockage.autour(niveau, f.getBlockPos());
        // Ventes tirées du coffre
        if (coffre != null) {
            int pains = Stockage.compter(coffre, p -> p.is(Items.BREAD)) / 6;
            if (pains > 0) {
                offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 1), new ItemStack(Items.BREAD, 6), Math.min(pains, 8), 2, 0.05F));
            }
            Item planche = plancheLaPlusAbondante(coffre);
            if (planche != null) {
                int lots = Stockage.compter(coffre, p -> p.is(planche)) / 16;
                if (lots > 0) {
                    offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 1), new ItemStack(planche, 16), Math.min(lots, 4), 2, 0.05F));
                }
            }
        }
        // Achats rangés dans le coffre
        offres.add(new MerchantOffer(new ItemCost(Items.WHEAT, 20), new ItemStack(Items.EMERALD), 8, 2, 0.05F));
        offres.add(new MerchantOffer(new ItemCost(Items.OAK_LOG, 12), new ItemStack(Items.EMERALD), 8, 2, 0.05F));
        offres.add(new MerchantOffer(new ItemCost(Items.SPRUCE_LOG, 12), new ItemStack(Items.EMERALD), 8, 2, 0.05F));
        objet("fourrure_de_loup").ifPresent(o ->
                offres.add(new MerchantOffer(new ItemCost(o, 2), new ItemStack(Items.EMERALD), 6, 3, 0.05F)));
        objet("venaison_crue").ifPresent(o ->
                offres.add(new MerchantOffer(new ItemCost(o, 4), new ItemStack(Items.EMERALD), 6, 2, 0.05F)));
        // Marchés : le marchand achète le minerai et vend des outils
        if (f != null && f.aRecherche(fr.terresoubliees.technology.Recherche.MARCHES)) {
            offres.add(new MerchantOffer(new ItemCost(Items.RAW_IRON, 6), new ItemStack(Items.EMERALD), 8, 3, 0.05F));
            offres.add(new MerchantOffer(new ItemCost(Items.COAL, 16), new ItemStack(Items.EMERALD), 8, 2, 0.05F));
            offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 3), new ItemStack(Items.IRON_PICKAXE), 2, 5, 0.05F));
            offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 2), new ItemStack(Items.BOW), 2, 5, 0.05F));
        }
        // Comptoirs : rachat des lingots
        if (f != null && f.aRecherche(fr.terresoubliees.technology.Recherche.COMPTOIRS)) {
            for (String lingot : new String[] {"lingot_etain", "lingot_argent", "lingot_bronze"}) {
                objet(lingot).ifPresent(o -> offres.add(new MerchantOffer(new ItemCost(o, 4), new ItemStack(Items.EMERALD), 8, 4, 0.05F)));
            }
            objet("lingot_mithril").ifPresent(o -> offres.add(new MerchantOffer(new ItemCost(o, 1), new ItemStack(Items.EMERALD, 6), 4, 10, 0.05F)));
        }
        // Rumeurs : direction de la crypte du Roi Oublié la plus proche
        objet("parchemin_rumeur").ifPresent(o ->
                offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 2), new ItemStack(o), 4, 5, 0.05F)));
        // Plans de construction
        objet("plan_chaumiere").ifPresent(o ->
                offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 3), new ItemStack(o), 2, 5, 0.05F)));
        objet("plan_boulangerie").ifPresent(o ->
                offres.add(new MerchantOffer(new ItemCost(Items.EMERALD, 4), new ItemStack(o), 1, 5, 0.05F)));
        return offres;
    }

    /** Après un échange : les marchandises achetées vont au coffre, celles vendues en sont retirées. */
    public static void apresEchange(ServerLevel niveau, EntiteFondation f, MerchantOffer offre) {
        Container coffre = f == null ? null : Stockage.autour(niveau, f.getBlockPos());
        if (coffre == null) {
            return;
        }
        ItemStack resultat = offre.getResult();
        if (resultat.is(Items.EMERALD)) {
            ItemStack achat = offre.getItemCostA().itemStack().copy();
            Stockage.inserer(coffre, achat);
        } else if (resultat.is(Items.BREAD) || resultat.is(ItemTags.PLANKS)) {
            Stockage.prendre(coffre, p -> p.is(resultat.getItem()), resultat.getCount());
        }
    }

    private static Item plancheLaPlusAbondante(Container c) {
        Item meilleure = null;
        int max = 0;
        for (int i = 0; i < c.getContainerSize(); i++) {
            ItemStack p = c.getItem(i);
            if (!p.isEmpty() && p.is(ItemTags.PLANKS)) {
                int n = Stockage.compter(c, q -> q.is(p.getItem()));
                if (n > max) {
                    max = n;
                    meilleure = p.getItem();
                }
            }
        }
        return meilleure;
    }

    private static Optional<Item> objet(String chemin) {
        return BuiltInRegistries.ITEM.getOptional(Identifier.fromNamespaceAndPath(TerresOubliees.MODID, chemin));
    }
}
