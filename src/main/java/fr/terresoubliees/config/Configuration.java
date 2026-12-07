package fr.terresoubliees.config;

import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * Paramètres modifiables du mod, propres à chaque monde (fichier &lt;monde&gt;/serverconfig/terresoubliees-server.toml).
 * <p>Type « serveur » : en multijoueur, c'est le serveur qui décide (raids, événements, difficulté…),
 * et chaque monde peut avoir ses propres réglages. Les options de gameplay viendront s'ajouter ici au fil des phases.
 */
public final class Configuration {
    private static final ModConfigSpec.Builder CONSTRUCTEUR = new ModConfigSpec.Builder();

    public static final ModConfigSpec.BooleanValue JOURNAL_DETAILLE = CONSTRUCTEUR
            .comment("Écrit dans le journal la liste du contenu chargé au démarrage du serveur (aide au débogage).")
            .define("journalDetaille", false);

    public static final ModConfigSpec SPEC = CONSTRUCTEUR.build();

    private Configuration() {}
}
