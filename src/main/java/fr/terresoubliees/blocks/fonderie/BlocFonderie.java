package fr.terresoubliees.blocks.fonderie;

import fr.terresoubliees.blocks.ModEntitesBloc;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Fonderie : atelier orientable qui fond les alliages (bronze, acier). Sa gueule s'allume et éclaire pendant la fonte.
 * Clic droit pour ouvrir son menu ; un comparateur lit son remplissage.
 */
public class BlocFonderie extends Block implements EntityBlock {
    public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty LIT = BlockStateProperties.LIT;

    public BlocFonderie(BlockBehaviour.Properties proprietes) {
        super(proprietes);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(LIT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> constructeur) {
        constructeur.add(FACING, LIT);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext contexte) {
        return defaultBlockState().setValue(FACING, contexte.getHorizontalDirection().getOpposite());
    }

    @Override
    protected BlockState rotate(BlockState etat, Rotation rotation) {
        return etat.setValue(FACING, rotation.rotate(etat.getValue(FACING)));
    }

    @Override
    protected BlockState mirror(BlockState etat, Mirror miroir) {
        return etat.rotate(miroir.getRotation(etat.getValue(FACING)));
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState etat, Level niveau, BlockPos pos, Player joueur, BlockHitResult impact) {
        if (!niveau.isClientSide() && niveau.getBlockEntity(pos) instanceof EntiteFonderie fonderie) {
            joueur.openMenu(fonderie);
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState etat) {
        return new EntiteFonderie(pos, etat);
    }

    @Override
    @SuppressWarnings("unchecked")
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level niveau, BlockState etat, BlockEntityType<T> type) {
        if (niveau.isClientSide() || type != ModEntitesBloc.FONDERIE.get()) {
            return null;
        }
        return (BlockEntityTicker<T>) (BlockEntityTicker<EntiteFonderie>) EntiteFonderie::tickServeur;
    }

    @Override
    protected boolean hasAnalogOutputSignal(BlockState etat) {
        return true;
    }

    @Override
    protected int getAnalogOutputSignal(BlockState etat, Level niveau, BlockPos pos, Direction cote) {
        return AbstractContainerMenu.getRedstoneSignalFromBlockEntity(niveau.getBlockEntity(pos));
    }
}
