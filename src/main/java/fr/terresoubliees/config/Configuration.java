package fr.terresoubliees.config;

import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Paramètres modifiables du mod (fichier config/terresoubliees-common.toml).
 * <p>Les options de gameplay (événements, difficulté des raids…) viendront s'ajouter ici au fil des phases.
 */
public final class Configuration {
    private static final ModConfigSpec.Builder CONSTRUCTEUR = new ModConfigSpec.Builder();

    public static final ModConfigSpec.BooleanValue JOURNAL_DETAILLE = CONSTRUCTEUR
            .comment("Écrit dans le journal la liste du contenu chargé au démarrage du serveur (aide au débogage).")
            .define("journalDetaille", false);

    public static final ModConfigSpec SPEC = CONSTRUCTEUR.build();

    private Configuration() {}
}
