package fr.terresoubliees.village;

import fr.terresoubliees.production.Stockage;
import fr.terresoubliees.technology.Recherche;
import fr.terresoubliees.ui.ModMenus;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/**
 * Conseil du village (clic droit sur la pierre de fondation) : arbre des recherches et niveaux des bâtiments.
 * Pas d'emplacements d'objets ; tout passe par des données synchronisées (petits entiers) et par les boutons du menu
 * ({@link #clickMenuButton}), comme la table d'enchantement : rien à ajouter au protocole réseau.
 * <p>Données : état de chaque recherche (voir {@link EntiteFondation#etat}), avancement de la recherche en cours,
 * niveau, population, capacité, nombre de recherches et de bâtiments, puis pour chaque bâtiment son plan
 * (indice dans {@link Plan#TOUS} + 1), son niveau et l'état de son amélioration.
 * <p>Boutons : 0 à 15 lancent la recherche de même rang ; 100 + i améliore le bâtiment n° i.
 */
public class MenuConseil extends AbstractContainerMenu {
    public static final int RECHERCHES = Recherche.values().length;
    public static final int MAX_BATIMENTS = 24;
    public static final int I_PROGRES = RECHERCHES;
    public static final int I_NIVEAU = I_PROGRES + 1;
    public static final int I_POPULATION = I_NIVEAU + 1;
    public static final int I_CAPACITE = I_POPULATION + 1;
    public static final int I_NB_RECHERCHES = I_CAPACITE + 1;
    public static final int I_NB_BATIMENTS = I_NB_RECHERCHES + 1;
    public static final int I_PLANS = I_NB_BATIMENTS + 1;
    public static final int I_NIVEAUX = I_PLANS + MAX_BATIMENTS;
    public static final int I_AMELIORATIONS = I_NIVEAUX + MAX_BATIMENTS;
    public static final int TAILLE = I_AMELIORATIONS + MAX_BATIMENTS;
    public static final int BOUTON_BATIMENT = 100;

    private final ContainerData donnees;
    private final EntiteFondation fondation;

    /** Côté client : les données arrivent par le réseau. */
    public MenuConseil(int id, Inventory inventaire) {
        this(id, inventaire, null, new SimpleContainerData(TAILLE));
    }

    /** Côté serveur. */
    public MenuConseil(int id, Inventory inventaire, EntiteFondation f) {
        this(id, inventaire, f, donneesDe(f));
    }

    private MenuConseil(int id, Inventory inventaire, EntiteFondation f, ContainerData donnees) {
        super(ModMenus.CONSEIL.get(), id);
        checkContainerDataCount(donnees, TAILLE);
        this.fondation = f;
        this.donnees = donnees;
        addDataSlots(donnees);
    }

    private static ContainerData donneesDe(EntiteFondation f) {
        return new ContainerData() {
            private Container stockage;
            private long relu = -1;

            private Container stockage() {
                long t = f.getLevel() == null ? 0 : f.getLevel().getGameTime();
                if (t != relu) { // un seul repérage du coffre par tick
                    relu = t;
                    stockage = f.getLevel() == null ? null : Stockage.autour(f.getLevel(), f.getBlockPos());
                }
                return stockage;
            }

            @Override
            public int get(int i) {
                if (i < RECHERCHES) {
                    return f.etat(Recherche.values()[i], stockage());
                }
                if (i == I_PROGRES) {
                    return f.progresRecherche();
                }
                if (i == I_NIVEAU) {
                    return f.niveauVillage();
                }
                if (i == I_POPULATION) {
                    return f.getLevel() == null ? 0 : f.habitants(f.getLevel()).size();
                }
                if (i == I_CAPACITE) {
                    return f.capacite();
                }
                if (i == I_NB_RECHERCHES) {
                    return f.nombreRecherches();
                }
                if (i == I_NB_BATIMENTS) {
                    return f.batiments().size();
                }
                int k;
                if (i < I_NIVEAUX) {
                    k = i - I_PLANS;
                    return k < f.batiments().size() ? Plan.TOUS.indexOf(f.batiments().get(k).plan()) + 1 : 0;
                }
                if (i < I_AMELIORATIONS) {
                    k = i - I_NIVEAUX;
                    return k < f.batiments().size() ? f.batiments().get(k).niveau() : 0;
                }
                k = i - I_AMELIORATIONS;
                return f.etatAmelioration(k, stockage());
            }

            @Override
            public void set(int i, int valeur) {
            }

            @Override
            public int getCount() {
                return TAILLE;
            }
        };
    }

    public int donnee(int i) {
        return donnees.get(i);
    }

    @Override
    public boolean clickMenuButton(Player joueur, int bouton) {
        if (fondation == null || !(joueur instanceof ServerPlayer sp) || !(fondation.getLevel() instanceof ServerLevel niveau)) {
            return false;
        }
        Component message;
        boolean reussi;
        if (bouton >= 0 && bouton < RECHERCHES) {
            Recherche r = Recherche.values()[bouton];
            message = fondation.lancerRecherche(niveau, r);
            reussi = fondation.rechercheEnCours() == r;
        } else if (bouton >= BOUTON_BATIMENT && bouton < BOUTON_BATIMENT + MAX_BATIMENTS) {
            int i = bouton - BOUTON_BATIMENT;
            int avant = i < fondation.batiments().size() ? fondation.batiments().get(i).niveau() : 0;
            message = fondation.ameliorer(niveau, i);
            reussi = i < fondation.batiments().size() && fondation.batiments().get(i).niveau() > avant;
        } else {
            return false;
        }
        if (!reussi) {
            sp.sendSystemMessage(message);
        }
        broadcastChanges();
        return true;
    }

    @Override
    public ItemStack quickMoveStack(Player joueur, int index) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean stillValid(Player joueur) {
        return fondation == null || !fondation.isRemoved()
                && joueur.distanceToSqr(Vec3.atCenterOf(fondation.getBlockPos())) <= 64.0;
    }
}
