package fr.terresoubliees.entities;

import com.geckolib.animation.RawAnimation;

/** Animations propres aux ennemis (fichiers produits par outils/ennemis.py). */
public final class Animations {
    public static final RawAnimation TIR = RawAnimation.begin().thenPlay("attack.shoot");
    public static final RawAnimation COUP_LOURD = RawAnimation.begin().thenPlay("attack.heavy");
    public static final RawAnimation INVOCATION = RawAnimation.begin().thenPlay("misc.summon");

    private Animations() {}
}
