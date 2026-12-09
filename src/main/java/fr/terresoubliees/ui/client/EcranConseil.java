package fr.terresoubliees.ui.client;

import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.technology.Recherche;
import fr.terresoubliees.village.EntiteFondation;
import fr.terresoubliees.village.MenuConseil;
import fr.terresoubliees.village.Plan;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Écran du conseil du village, sur parchemin : en-tête (niveau, population, recherches, exigences du prochain
 * niveau), onglet « Recherches » (l'arbre en six colonnes, une par branche, liens entre prérequis, survol = détail et
 * coût, clic = lancer) et onglet « Bâtiments » (chaque bâtiment avec son niveau et un bouton d'amélioration).
 */
public class EcranConseil extends AbstractContainerScreen<MenuConseil> {
    private static final Identifier PARCHEMIN = Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "textures/gui/carnet.png");

    private static final int LARGEUR = 300;
    private static final int HAUTEUR = 222;
    private static final int ENCRE = 0xFF3A2A1A;
    private static final int ENCRE_CLAIRE = 0xFF6A4E30;
    private static final int CADRE = 0xFF4A3220;
    private static final int CADRE_CLAIR = 0xFF8A6238;

    private static final int COL0 = 6;
    private static final int COL = 48;
    private static final int TUILE_L = 40;
    private static final int TUILE_H = 30;
    private static final int Y_ARBRE = 92;
    private static final int RANG = 38;

    private static final int ONGLET_RECHERCHES = 200;
    private static final int ONGLET_BATIMENTS = 201;

    private boolean ongletBatiments;

    public EcranConseil(MenuConseil menu, Inventory inventaire, Component titre) {
        super(menu, inventaire, titre, LARGEUR, HAUTEUR);
    }

    private int d(int i) {
        return this.menu.donnee(i);
    }

    // ------------------------------------------------------------------ dessin

    @Override
    public void extractBackground(GuiGraphicsExtractor g, int sx, int sy, float partiel) {
        super.extractBackground(g, sx, sy, partiel);
        int l = this.leftPos;
        int t = this.topPos;
        // Cadre de bois et parchemin
        g.fill(l - 3, t - 3, l + LARGEUR + 3, t + HAUTEUR + 3, CADRE);
        g.fill(l - 2, t - 2, l + LARGEUR + 2, t + HAUTEUR + 2, CADRE_CLAIR);
        g.blit(RenderPipelines.GUI_TEXTURED, PARCHEMIN, l, t, 0.0F, 0.0F, LARGEUR, HAUTEUR, 240, 400, 240, 400);

        // En-tête
        g.centeredText(this.font, this.title, l + LARGEUR / 2, t + 7, 0xFF5A2A10);
        int niveau = Math.max(1, d(MenuConseil.I_NIVEAU));
        Component ligne = Component.translatable("conseil.terresoubliees.entete",
                Component.translatable("niveau.terresoubliees." + niveau), d(MenuConseil.I_POPULATION), d(MenuConseil.I_CAPACITE),
                d(MenuConseil.I_NB_BATIMENTS), d(MenuConseil.I_NB_RECHERCHES));
        g.centeredText(this.font, ligne, l + LARGEUR / 2, t + 20, ENCRE);
        g.centeredText(this.font, prochainNiveau(niveau), l + LARGEUR / 2, t + 32, ENCRE_CLAIRE);

        // Onglets
        onglet(g, l + 8, t + 46, Component.translatable("conseil.terresoubliees.recherches"), !ongletBatiments, sx, sy);
        onglet(g, l + 96, t + 46, Component.translatable("conseil.terresoubliees.batiments"), ongletBatiments, sx, sy);
        g.fill(l + 6, t + 61, l + LARGEUR - 6, t + 62, ENCRE_CLAIRE);

        if (ongletBatiments) {
            batiments(g, l, t, sx, sy);
        } else {
            arbre(g, l, t, sx, sy);
        }
    }

    private Component prochainNiveau(int niveau) {
        if (niveau >= 5) {
            return Component.translatable("conseil.terresoubliees.niveau_max");
        }
        int[] seuil = EntiteFondation.seuil(niveau + 1);
        MutableComponent c = Component.translatable("conseil.terresoubliees.prochain",
                Component.translatable("niveau.terresoubliees." + (niveau + 1)), seuil[0], seuil[1]);
        String[] exige = EntiteFondation.exigence(niveau + 1);
        if (exige != null) {
            Recherche r = Recherche.depuis(exige[0]);
            c.append(Component.translatable("conseil.terresoubliees.prochain_recherche",
                    r == null ? Component.literal(exige[0]) : r.nom(), exige[1]));
        }
        return c;
    }

    private void onglet(GuiGraphicsExtractor g, int x, int y, Component texte, boolean actif, int sx, int sy) {
        boolean survol = dans(sx, sy, x, y, 84, 14);
        g.fill(x, y, x + 84, y + 14, actif ? 0xFF8A6238 : survol ? 0xFFC8AA78 : 0xFFB89A68);
        g.outline(x, y, 84, 14, CADRE);
        g.centeredText(this.font, texte, x + 42, y + 3, actif ? 0xFFF4E8C8 : ENCRE);
    }

    // ------------------------------------------------------------------ onglet recherches

    private int xTuile(Recherche r) {
        return this.leftPos + COL0 + r.branche().ordinal() * COL + (COL - TUILE_L) / 2;
    }

    private int yTuile(Recherche r) {
        return this.topPos + Y_ARBRE + r.ligne() * RANG;
    }

    private void arbre(GuiGraphicsExtractor g, int l, int t, int sx, int sy) {
        for (Recherche.Branche b : Recherche.Branche.values()) {
            int cx = l + COL0 + b.ordinal() * COL + COL / 2;
            g.centeredText(this.font, Component.translatable("branche.terresoubliees." + b.name().toLowerCase(java.util.Locale.ROOT) + ".court"),
                    cx, t + 70, 0xFF5A2A10);
            g.fill(cx - 16, t + 80, cx + 16, t + 81, ENCRE_CLAIRE);
        }
        // Liens entre une recherche et son prérequis de la même branche
        for (Recherche r : Recherche.values()) {
            for (String id : r.prerequis()) {
                Recherche pre = Recherche.depuis(id);
                if (pre != null && pre.branche() == r.branche()) {
                    int x = xTuile(r) + TUILE_L / 2;
                    int couleur = d(pre.ordinal()) == EntiteFondation.TERMINEE ? 0xFF5A8A3A : 0xFF8A7A62;
                    g.fill(x - 1, yTuile(pre) + TUILE_H, x + 1, yTuile(r), couleur);
                }
            }
        }
        Recherche survolee = null;
        for (Recherche r : Recherche.values()) {
            int x = xTuile(r);
            int y = yTuile(r);
            int etat = d(r.ordinal());
            boolean survol = dans(sx, sy, x, y, TUILE_L, TUILE_H);
            if (survol) {
                survolee = r;
            }
            int fond = switch (etat) {
                case EntiteFondation.TERMINEE -> 0xFF6E9A48;
                case EntiteFondation.EN_COURS -> 0xFFD8B050;
                case EntiteFondation.DISPONIBLE -> survol ? 0xFFFFF2CC : 0xFFF0DEB0;
                case EntiteFondation.SANS_RESSOURCES -> 0xFFD8A888;
                case EntiteFondation.EN_ATTENTE -> 0xFFD8C8A0;
                default -> 0xFF9A8E80;
            };
            g.fill(x, y, x + TUILE_L, y + TUILE_H, fond);
            g.outline(x, y, TUILE_L, TUILE_H, survol ? 0xFF2A1A0A : CADRE);
            g.item(r.icone(), x + TUILE_L / 2 - 8, y + 3);
            if (etat == EntiteFondation.VERROUILLEE) {
                g.fill(x + 1, y + 1, x + TUILE_L - 1, y + TUILE_H - 1, 0x88504840);
            }
            // Barre d'état en bas de la tuile
            int by = y + TUILE_H - 7;
            g.fill(x + 3, by, x + TUILE_L - 3, by + 4, 0xFF4A3A2A);
            int plein = switch (etat) {
                case EntiteFondation.TERMINEE -> TUILE_L - 6;
                case EntiteFondation.EN_COURS -> (TUILE_L - 6) * d(MenuConseil.I_PROGRES) / 100;
                default -> 0;
            };
            if (plein > 0) {
                g.fill(x + 3, by, x + 3 + plein, by + 4, etat == EntiteFondation.TERMINEE ? 0xFF9AD86A : 0xFFFFD86A);
            }
        }
        // Recherche en cours, en bas
        Recherche enCours = null;
        for (Recherche r : Recherche.values()) {
            if (d(r.ordinal()) == EntiteFondation.EN_COURS) {
                enCours = r;
            }
        }
        Component bas = enCours == null ? Component.translatable("conseil.terresoubliees.aucune")
                : Component.translatable("conseil.terresoubliees.en_cours", enCours.nom(), d(MenuConseil.I_PROGRES));
        g.centeredText(this.font, bas, l + LARGEUR / 2, t + HAUTEUR - 14, ENCRE);
        if (survolee != null) {
            g.setTooltipForNextFrame(this.font, detail(survolee), Optional.empty(), sx, sy);
        }
    }

    private List<Component> detail(Recherche r) {
        List<Component> lignes = new ArrayList<>();
        lignes.add(r.nom().copy().withStyle(ChatFormatting.GOLD, ChatFormatting.BOLD));
        lignes.add(Component.translatable("branche.terresoubliees." + r.branche().name().toLowerCase(java.util.Locale.ROOT))
                .withStyle(ChatFormatting.DARK_GRAY));
        lignes.add(r.description().copy().withStyle(ChatFormatting.GRAY));
        lignes.add(Component.translatable("conseil.terresoubliees.cout", couts(r.couts())).withStyle(ChatFormatting.WHITE));
        lignes.add(Component.translatable("conseil.terresoubliees.duree", r.duree() >= 60
                ? Component.translatable("recherche.terresoubliees.minutes", r.duree() / 60)
                : Component.translatable("recherche.terresoubliees.secondes", r.duree())).withStyle(ChatFormatting.WHITE));
        if (!r.prerequis().isEmpty()) {
            MutableComponent pre = Component.empty();
            for (String id : r.prerequis()) {
                Recherche p = Recherche.depuis(id);
                if (!pre.getSiblings().isEmpty()) {
                    pre.append(", ");
                }
                pre.append(p == null ? Component.literal(id) : p.nom());
            }
            lignes.add(Component.translatable("conseil.terresoubliees.prerequis", pre).withStyle(ChatFormatting.WHITE));
        }
        if (r.niveauVillage() > 1) {
            lignes.add(Component.translatable("conseil.terresoubliees.niveau_requis",
                    Component.translatable("niveau.terresoubliees." + r.niveauVillage())).withStyle(ChatFormatting.WHITE));
        }
        String cle = switch (d(r.ordinal())) {
            case EntiteFondation.TERMINEE -> "terminee";
            case EntiteFondation.EN_COURS -> "en_cours_court";
            case EntiteFondation.DISPONIBLE -> "cliquer";
            case EntiteFondation.SANS_RESSOURCES -> "sans_ressources";
            case EntiteFondation.EN_ATTENTE -> "en_attente";
            default -> "verrouillee";
        };
        ChatFormatting style = switch (d(r.ordinal())) {
            case EntiteFondation.TERMINEE, EntiteFondation.DISPONIBLE -> ChatFormatting.GREEN;
            case EntiteFondation.EN_COURS -> ChatFormatting.YELLOW;
            default -> ChatFormatting.RED;
        };
        lignes.add(Component.translatable("conseil.terresoubliees." + cle, d(MenuConseil.I_PROGRES)).withStyle(style));
        return lignes;
    }

    private static Component couts(List<Recherche.Cout> couts) {
        MutableComponent c = Component.empty();
        for (Recherche.Cout cout : couts) {
            if (!c.getSiblings().isEmpty()) {
                c.append(", ");
            }
            c.append(cout.nombre() + " × ").append(cout.nom());
        }
        return c;
    }

    // ------------------------------------------------------------------ onglet bâtiments

    private static final int LIGNES = 8;
    private static final int Y_LISTE = 70;
    private static final int H_LIGNE = 17;
    private static final int L_COLONNE = 142;

    private int xLigne(int i) {
        return this.leftPos + 8 + (i / LIGNES) * (L_COLONNE + 4);
    }

    private int yLigne(int i) {
        return this.topPos + Y_LISTE + (i % LIGNES) * H_LIGNE;
    }

    private void batiments(GuiGraphicsExtractor g, int l, int t, int sx, int sy) {
        int n = Math.min(d(MenuConseil.I_NB_BATIMENTS), Math.min(MenuConseil.MAX_BATIMENTS, LIGNES * 2));
        if (n == 0) {
            g.textWithWordWrap(this.font, Component.translatable("conseil.terresoubliees.aucun_batiment"), l + 16, t + 80, LARGEUR - 32,
                    ENCRE, false);
        }
        List<Component> infobulle = null;
        for (int i = 0; i < n; i++) {
            int x = xLigne(i);
            int y = yLigne(i);
            int planIndex = d(MenuConseil.I_PLANS + i) - 1;
            String plan = planIndex >= 0 && planIndex < Plan.TOUS.size() ? Plan.TOUS.get(planIndex) : "?";
            int niveau = Math.max(1, d(MenuConseil.I_NIVEAUX + i));
            int etat = d(MenuConseil.I_AMELIORATIONS + i);
            g.fill(x, y, x + L_COLONNE, y + H_LIGNE - 1, (i % 2 == 0) ? 0x30FFFFFF : 0x18000000);
            ItemStack icone = new ItemStack(BuiltInRegistries.ITEM.getOptional(
                    Identifier.fromNamespaceAndPath(TerresOubliees.MODID, "plan_" + plan)).orElse(Items.PAPER));
            g.item(icone, x, y);
            g.text(this.font, Component.translatable("plan.terresoubliees." + plan), x + 18, y + 4, ENCRE, false);
            // Niveau : trois losanges
            for (int k = 0; k < EntiteFondation.NIVEAU_BATIMENT_MAX; k++) {
                int px = x + L_COLONNE - 44 + k * 7;
                g.fill(px, y + 5, px + 5, y + 10, k < niveau ? 0xFFD8A030 : 0xFF8A7A62);
            }
            // Bouton d'amélioration
            int bx = x + L_COLONNE - 20;
            if (etat != 0) {
                boolean survol = dans(sx, sy, bx, y + 1, 18, 14);
                int fond = etat == 1 ? (survol ? 0xFF8AC860 : 0xFF6EA848) : (survol ? 0xFFC8A890 : 0xFFA89080);
                g.fill(bx, y + 1, bx + 18, y + 15, fond);
                g.outline(bx, y + 1, 18, 14, CADRE);
                g.centeredText(this.font, "▲", bx + 9, y + 4, 0xFFFFFFFF);
                if (survol) {
                    infobulle = amelioration(plan, niveau + 1, etat);
                }
            }
        }
        g.textWithWordWrap(this.font, Component.translatable("conseil.terresoubliees.aide_batiments"), l + 10, t + HAUTEUR - 24,
                LARGEUR - 20, ENCRE_CLAIRE, false);
        if (infobulle != null) {
            g.setTooltipForNextFrame(this.font, infobulle, Optional.empty(), sx, sy);
        }
    }

    private List<Component> amelioration(String plan, int vise, int etat) {
        List<Component> lignes = new ArrayList<>();
        lignes.add(Component.translatable("conseil.terresoubliees.ameliorer", Component.translatable("plan.terresoubliees." + plan), vise)
                .withStyle(ChatFormatting.GOLD));
        lignes.add(Component.translatable("conseil.terresoubliees.effet_niveau").withStyle(ChatFormatting.GRAY));
        lignes.add(Component.translatable("conseil.terresoubliees.cout", couts(EntiteFondation.coutAmelioration(vise))).withStyle(ChatFormatting.WHITE));
        lignes.add(Component.translatable("conseil.terresoubliees.prerequis", EntiteFondation.rechercheAmelioration(vise).nom())
                .withStyle(ChatFormatting.WHITE));
        lignes.add(Component.translatable(switch (etat) {
            case 1 -> "conseil.terresoubliees.cliquer_ameliorer";
            case 2 -> "conseil.terresoubliees.recherche_manquante";
            default -> "conseil.terresoubliees.sans_ressources";
        }).withStyle(etat == 1 ? ChatFormatting.GREEN : ChatFormatting.RED));
        return lignes;
    }

    // ------------------------------------------------------------------ souris

    private static boolean dans(double sx, double sy, int x, int y, int l, int h) {
        return sx >= x && sx < x + l && sy >= y && sy < y + h;
    }

    /** Élément sous la souris : bouton du menu, onglet, ou -1. */
    private int cible(double sx, double sy) {
        int l = this.leftPos;
        int t = this.topPos;
        if (dans(sx, sy, l + 8, t + 46, 84, 14)) {
            return ONGLET_RECHERCHES;
        }
        if (dans(sx, sy, l + 96, t + 46, 84, 14)) {
            return ONGLET_BATIMENTS;
        }
        if (!ongletBatiments) {
            for (Recherche r : Recherche.values()) {
                if (dans(sx, sy, xTuile(r), yTuile(r), TUILE_L, TUILE_H)) {
                    return r.ordinal();
                }
            }
            return -1;
        }
        int n = Math.min(d(MenuConseil.I_NB_BATIMENTS), Math.min(MenuConseil.MAX_BATIMENTS, LIGNES * 2));
        for (int i = 0; i < n; i++) {
            if (dans(sx, sy, xLigne(i) + L_COLONNE - 20, yLigne(i) + 1, 18, 14)) {
                return MenuConseil.BOUTON_BATIMENT + i;
            }
        }
        return -1;
    }

    @Override
    public boolean mouseClicked(MouseButtonEvent evenement, boolean double_) {
        int c = cible(evenement.x(), evenement.y());
        if (c == ONGLET_RECHERCHES || c == ONGLET_BATIMENTS) {
            ongletBatiments = c == ONGLET_BATIMENTS;
            return true;
        }
        if (c >= 0 && this.minecraft != null && this.minecraft.gameMode != null) {
            this.minecraft.gameMode.handleInventoryButtonClick(this.menu.containerId, c);
            return true;
        }
        return super.mouseClicked(evenement, double_);
    }

    @Override
    protected void extractLabels(GuiGraphicsExtractor g, int sx, int sy) {
        // Titre et en-tête sont dessinés avec le fond (pas d'inventaire dans cet écran)
    }
}
