from engine.core.container import HandlerContainer


# NOTE this doesn't handle ties rn
def check_win(players, handlers: HandlerContainer):
    gold = {}
    for p in players:
        castle = handlers.player_handler.get_castle(p)
        g = handlers.gold_handler.get_gold(castle)
        if g >= handlers.config.game.winning_gold:
            gold[g] = p

    if not gold:
        return None
    return gold[max(gold)]
