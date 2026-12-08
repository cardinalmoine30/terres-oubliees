package fr.terresoubliees.ui.client;

import fr.terresoubliees.blocks.fonderie.MenuFonderie;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.production.RecettesFonderie;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * Écran de la fonderie : fond peint (pierre de forge, cadre de bois et coins de fer, emplacements creusés),
 * flamme de chaleur et flèche de métal en fusion, et à droite le carnet des alliages sur parchemin.
 */
public class EcranFonderie extends AbstractContainerScreen<MenuFonderie> {
    // Palette « forge » cohérente avec l'univers médiéval
    private static final int TEXTE = 0xFFE8D6B0;
    private static final int BRAISE = 0xFFFF8A1C;
    private static final int BRAISE_CLAIRE = 0xFFFFD25A;

    private static final int LARGEUR_CARNET = 120;

    public EcranFonderie(MenuFonderie menu, Inventory inventaire, Component titre) {
        super(menu, inventaire, titre, 176, 166);
        this.inventoryLabelY = 166 - 94;
    }

    // Textures peintes (4 pixels d'image par pixel d'interface), produites par outils/rustique/interface.py
    private static final Identifier FOND_PEINT = tex("fonderie");
    private static final Identifier FLAMME = tex("fonderie_flamme");
    private static final Identifier FLECHE = tex("fonderie_fleche");
    private static final Identifier CARNET = tex("carnet");
    private static final int ENCRE = 0xFF3A2A1A;
    private static final int ENCRE_CLAIRE = 0xFF6A4E30;

    private static Identifier tex(String nom) {
        return Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "textures/gui/" + nom + ".png");
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int sourisX, int sourisY, float partiel) {
        super.extractBackground(g, sourisX, sourisY, partiel);
        int l = this.leftPos;
        int t = this.topPos;
        g.blit(RenderPipelines.GUI_TEXTURED, FOND_PEINT, l, t, 0.0F, 0.0F, this.imageWidth, this.imageHeight,
                this.imageWidth * 4, this.imageHeight * 4, 704, 664);

        // Flamme : la partie allumée monte avec la chaleur restante
        int fx = l + MenuFonderie.X_COMBUSTIBLE + 1;
        int fy = t + MenuFonderie.Y_COMBUSTIBLE - 15;
        int h = this.menu.chaleur(14);
        if (h > 0) {
            g.blit(RenderPipelines.GUI_TEXTURED, FLAMME, fx, fy + 14 - h, 0.0F, (14 - h) * 4.0F, 14, h, 56, h * 4, 56, 56);
        }
        // Flèche de métal en fusion : du creuset vers le résultat
        int p = this.menu.progression(24);
        if (p > 0) {
            g.blit(RenderPipelines.GUI_TEXTURED, FLECHE, l + 86, t + 36, 0.0F, 0.0F, p, 14, p * 4, 56, 96, 56);
        }
        // Creuset : la rainure rougeoie quand la fonderie chauffe
        if (this.menu.chauffe()) {
            g.fill(l + 38, t + 35, l + 80, t + 37, BRAISE);
            g.fill(l + 40, t + 35, l + 78, t + 36, BRAISE_CLAIRE);
        }

        carnet(g, l + this.imageWidth + 4, t);
    }

    /** Carnet des alliages : chaque recette avec ses icônes et quantités. */
    private void carnet(GuiGraphicsExtractor g, int x, int y) {
        if (x + LARGEUR_CARNET > this.width - 2) {
            return; // pas la place à droite (petit écran) : le carnet est masqué
        }
        int hauteur = 20 + RecettesFonderie.TOUTES.size() * 24 + 30;
        g.blit(RenderPipelines.GUI_TEXTURED, CARNET, x, y, 0.0F, 0.0F, LARGEUR_CARNET, hauteur - 4,
                LARGEUR_CARNET * 4, (hauteur - 4) * 4, 480, 800);
        g.blit(RenderPipelines.GUI_TEXTURED, CARNET, x, y + hauteur - 4, 0.0F, 784.0F, LARGEUR_CARNET, 4,
                LARGEUR_CARNET * 4, 16, 480, 800);
        g.text(this.font, Component.translatable("container.terresoubliees.fonderie.recettes"), x + 6, y + 6, ENCRE, false);
        int ly = y + 20;
        for (RecettesFonderie.Recette r : RecettesFonderie.TOUTES) {
            icone(g, r.a().exemple().get(), x + 6, ly);
            g.text(this.font, "+", x + 26, ly + 5, ENCRE, false);
            icone(g, r.b().exemple().get(), x + 34, ly);
            g.text(this.font, "→", x + 56, ly + 5, 0xFF9A3A14, false);
            icone(g, r.nouveauResultat(), x + 68, ly);
            g.text(this.font, (r.duree() / 20) + " s", x + 90, ly + 5, ENCRE_CLAIRE, false);
            ly += 24;
        }
        g.textWithWordWrap(this.font, Component.translatable("container.terresoubliees.fonderie.combustible"),
                x + 8, ly, LARGEUR_CARNET - 16, ENCRE_CLAIRE, false);
    }

    private void icone(GuiGraphicsExtractor g, ItemStack pile, int x, int y) {
        g.fill(x - 1, y - 1, x + 17, y + 17, 0x40000000);
        g.item(pile, x, y);
        if (pile.getCount() > 1) {
            g.itemDecorations(this.font, pile, x, y, null);
        }
    }



    @Override
    protected void extractLabels(GuiGraphicsExtractor g, int sourisX, int sourisY) {
        g.text(this.font, this.title, this.titleLabelX, this.titleLabelY, TEXTE, false);
        g.text(this.font, this.playerInventoryTitle, this.inventoryLabelX, this.inventoryLabelY, TEXTE, false);
    }
}
