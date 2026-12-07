package fr.terresoubliees.ui.client;

import fr.terresoubliees.blocks.fonderie.MenuFonderie;
import fr.terresoubliees.production.RecettesFonderie;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;

/**
 * Écran de la fonderie, dessiné entièrement en code (pas de texture à maintenir) :
 * panneau de pierre chaude, emplacements, flamme de chaleur, flèche de progression,
 * et à droite le carnet des alliages connus.
 */
public class EcranFonderie extends AbstractContainerScreen<MenuFonderie> {
    // Palette « forge » cohérente avec l'univers médiéval
    private static final int FOND = 0xFF3A2E26;
    private static final int FOND_CLAIR = 0xFF54443A;
    private static final int BORD_CLAIR = 0xFF8A7460;
    private static final int BORD_SOMBRE = 0xFF1C1612;
    private static final int CASE = 0xFF241C17;
    private static final int TEXTE = 0xFFE8D6B0;
    private static final int BRAISE = 0xFFFF8A1C;
    private static final int BRAISE_CLAIRE = 0xFFFFD25A;
    private static final int METAL = 0xFFB8BEC6;

    private static final int LARGEUR_CARNET = 120;

    public EcranFonderie(MenuFonderie menu, Inventory inventaire, Component titre) {
        super(menu, inventaire, titre, 176, 166);
        this.inventoryLabelY = 166 - 94;
    }

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int sourisX, int sourisY, float partiel) {
        super.extractBackground(g, sourisX, sourisY, partiel);
        int l = this.leftPos;
        int t = this.topPos;
        cadre(g, l, t, this.imageWidth, this.imageHeight);

        // Emplacements de la fonderie et de l'inventaire
        caseObjet(g, l + MenuFonderie.X_A, t + MenuFonderie.Y_INGREDIENTS);
        caseObjet(g, l + MenuFonderie.X_B, t + MenuFonderie.Y_INGREDIENTS);
        caseObjet(g, l + MenuFonderie.X_COMBUSTIBLE, t + MenuFonderie.Y_COMBUSTIBLE);
        g.fill(l + MenuFonderie.X_RESULTAT - 5, t + MenuFonderie.Y_RESULTAT - 5,
                l + MenuFonderie.X_RESULTAT + 21, t + MenuFonderie.Y_RESULTAT + 21, BORD_SOMBRE);
        caseObjet(g, l + MenuFonderie.X_RESULTAT, t + MenuFonderie.Y_RESULTAT);
        for (int ligne = 0; ligne < 3; ligne++) {
            for (int col = 0; col < 9; col++) {
                caseObjet(g, l + 8 + col * 18, t + 84 + ligne * 18);
            }
        }
        for (int col = 0; col < 9; col++) {
            caseObjet(g, l + 8 + col * 18, t + 142);
        }

        // Flamme : hauteur = chaleur restante
        int fx = l + MenuFonderie.X_COMBUSTIBLE + 1;
        int fy = t + MenuFonderie.Y_COMBUSTIBLE - 15;
        g.fill(fx, fy, fx + 14, fy + 14, CASE);
        int h = this.menu.chaleur(14);
        if (h > 0) {
            g.fill(fx + 2, fy + 14 - h, fx + 12, fy + 14, BRAISE);
            g.fill(fx + 5, fy + 14 - Math.max(1, h * 2 / 3), fx + 9, fy + 14, BRAISE_CLAIRE);
        }

        // Flèche de progression : du creuset vers le résultat
        int ax = l + 86;
        int ay = t + 36;
        g.fill(ax, ay + 4, ax + 20, ay + 10, CASE);
        g.fill(ax + 20, ay, ax + 24, ay + 14, CASE);
        int p = this.menu.progression(24);
        if (p > 0) {
            g.fill(ax, ay + 5, ax + Math.min(p, 20), ay + 9, BRAISE);
            if (p > 20) {
                g.fill(ax + 20, ay + 1, ax + p, ay + 13, BRAISE_CLAIRE);
            }
        }
        // Creuset sous les ingrédients
        // Creuset : fine barre sous les ingrédients, au-dessus de la flamme
        g.fill(l + 38, t + 35, l + 80, t + 37, this.menu.chauffe() ? BRAISE : BORD_SOMBRE);

        carnet(g, l + this.imageWidth + 4, t);
    }

    /** Carnet des alliages : chaque recette avec ses icônes et quantités. */
    private void carnet(GuiGraphicsExtractor g, int x, int y) {
        if (x + LARGEUR_CARNET > this.width - 2) {
            return; // pas la place à droite (petit écran) : le carnet est masqué
        }
        int hauteur = 20 + RecettesFonderie.TOUTES.size() * 24 + 14;
        cadre(g, x, y, LARGEUR_CARNET, hauteur);
        g.text(this.font, Component.translatable("container.terresoubliees.fonderie.recettes"), x + 6, y + 6, TEXTE, false);
        int ly = y + 20;
        for (RecettesFonderie.Recette r : RecettesFonderie.TOUTES) {
            icone(g, r.a().exemple().get(), x + 6, ly);
            g.text(this.font, "+", x + 26, ly + 5, TEXTE, false);
            icone(g, r.b().exemple().get(), x + 34, ly);
            g.text(this.font, "→", x + 56, ly + 5, BRAISE_CLAIRE, false);
            icone(g, r.nouveauResultat(), x + 68, ly);
            g.text(this.font, (r.duree() / 20) + " s", x + 90, ly + 5, METAL, false);
            ly += 24;
        }
        g.fill(x + 7, ly + 2, x + 12, ly + 8, BRAISE);
        g.fill(x + 8, ly + 4, x + 11, ly + 8, BRAISE_CLAIRE);
        g.textWithWordWrap(this.font, Component.translatable("container.terresoubliees.fonderie.combustible"),
                x + 16, ly, LARGEUR_CARNET - 22, 0xFFBFAE90, false);
    }

    private void icone(GuiGraphicsExtractor g, ItemStack pile, int x, int y) {
        g.fill(x - 1, y - 1, x + 17, y + 17, CASE);
        g.item(pile, x, y);
        if (pile.getCount() > 1) {
            g.itemDecorations(this.font, pile, x, y, null);
        }
    }

    private static void cadre(GuiGraphicsExtractor g, int x, int y, int w, int h) {
        g.fill(x, y, x + w, y + h, FOND);
        g.fill(x + 2, y + 2, x + w - 2, y + h - 2, FOND_CLAIR);
        g.fill(x + 3, y + 3, x + w - 3, y + h - 3, FOND);
        g.fill(x, y, x + w, y + 1, BORD_CLAIR);
        g.fill(x, y, x + 1, y + h, BORD_CLAIR);
        g.fill(x, y + h - 1, x + w, y + h, BORD_SOMBRE);
        g.fill(x + w - 1, y, x + w, y + h, BORD_SOMBRE);
    }

    private static void caseObjet(GuiGraphicsExtractor g, int x, int y) {
        g.fill(x - 1, y - 1, x + 17, y + 17, BORD_SOMBRE);
        g.fill(x, y, x + 17, y + 17, BORD_CLAIR);
        g.fill(x, y, x + 16, y + 16, CASE);
    }

    @Override
    protected void extractLabels(GuiGraphicsExtractor g, int sourisX, int sourisY) {
        g.text(this.font, this.title, this.titleLabelX, this.titleLabelY, TEXTE, false);
        g.text(this.font, this.playerInventoryTitle, this.inventoryLabelX, this.inventoryLabelY, TEXTE, false);
    }
}
