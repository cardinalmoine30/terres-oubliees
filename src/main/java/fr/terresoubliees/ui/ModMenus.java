package fr.terresoubliees.ui;

import fr.terresoubliees.blocks.fonderie.MenuFonderie;
import fr.terresoubliees.core.TerresOubliees;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.MenuType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** Types de menus (interfaces avec emplacements d'objets). Leurs écrans sont associés dans {@code ui.client.ClientTerres}. */
public final class ModMenus {
    public static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, TerresOubliees.MODID);

    public static final DeferredHolder<MenuType<?>, MenuType<MenuFonderie>> FONDERIE =
            MENUS.register("fonderie", () -> new MenuType<>(MenuFonderie::new, FeatureFlags.DEFAULT_FLAGS));
    public static final DeferredHolder<MenuType<?>, MenuType<fr.terresoubliees.village.MenuConseil>> CONSEIL =
            MENUS.register("conseil", () -> new MenuType<>(fr.terresoubliees.village.MenuConseil::new, FeatureFlags.DEFAULT_FLAGS));

    private ModMenus() {}

    public static void enregistrer(IEventBus busMod) {
        MENUS.register(busMod);
    }
}
