from engine.core.container import HandlerContainer


def raid(castle_id, player_id, handlers: HandlerContainer):
    gold = int(
        handlers.config.raid.share_taken * handlers.gold_handler.get_gold(castle_id)
    )
    p_castle_id = handlers.player_handler.get_castle(player_id)

    handlers.gold_handler.add_gold(castle_id, -gold)
    handlers.gold_handler.add_gold(p_castle_id, gold)

    return gold
