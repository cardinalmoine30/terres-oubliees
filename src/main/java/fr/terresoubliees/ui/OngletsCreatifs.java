package fr.terresoubliees.ui;

import fr.terresoubliees.blocks.ModBlocs;
import fr.terresoubliees.core.TerresOubliees;
import fr.terresoubliees.items.Armures;
import fr.terresoubliees.items.Equipement;
import fr.terresoubliees.items.ModObjets;
import fr.terresoubliees.items.ObjetsVillage;
import fr.terresoubliees.items.Outils;
import fr.terresoubliees.resources.Metal;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Onglets du menu créatif, par thème : ressources, outils, équipement, village et nature. */
public final class OngletsCreatifs {
    public static final DeferredRegister<CreativeModeTab> ONGLETS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, TerresOubliees.MODID);

    static {
        ONGLETS.register("ressources", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + TerresOubliees.MODID + ".ressources"))
                .icon(() -> new ItemStack(ModBlocs.get(Metal.ETAIN.minerai()).get()))
                .displayItems((parametres, sortie) -> {
                    ModObjets.materiaux().forEach(o -> sortie.accept(o.get()));
                    ModBlocs.tous().values().forEach(b -> sortie.accept(b.get()));
                })
                .build());
        ONGLETS.register("outils", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + TerresOubliees.MODID + ".outils"))
                .icon(() -> new ItemStack(Outils.tous().get(0).get()))
                .displayItems((parametres, sortie) -> Outils.tous().forEach(o -> sortie.accept(o.get())))
                .build());
        ONGLETS.register("equipement", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + TerresOubliees.MODID + ".equipement"))
                .icon(() -> new ItemStack(Equipement.armes().get(1).get()))
                .displayItems((parametres, sortie) -> {
                    Equipement.armes().forEach(o -> sortie.accept(o.get()));
                    Equipement.armures().forEach(o -> sortie.accept(o.get()));
                    Armures.toutes().forEach(o -> sortie.accept(o.get()));
                })
                .build());
        ONGLETS.register("village", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + TerresOubliees.MODID + ".village"))
                .icon(() -> new ItemStack(ObjetsVillage.tous().get(0).get()))
                .displayItems((parametres, sortie) -> {
                    sortie.accept(ModBlocs.PIERRE_DE_FONDATION.get());
                    ObjetsVillage.tous().forEach(o -> sortie.accept(o.get()));
                })
                .build());
    }

    private OngletsCreatifs() {}

    public static void enregistrer(IEventBus busMod) {
        ONGLETS.register(busMod);
    }
}
