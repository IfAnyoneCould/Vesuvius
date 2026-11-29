from engine.core.container import HandlerContainer
from engine.core.rfid import RFIDProcessor
from engine.entities import player
from engine.entities import regions


def init_player(rfids, handlers: HandlerContainer, processor: RFIDProcessor):

    region = rfids["center"][2]
    region_id = handlers.region_handler.get_id(region)
    no_c = {p: id for p, id in rfids.items() if p != "center"}
    player_id = player.new_player(handlers, processor, region_id)

    to_write = {
        p: player.add_unit(player_id, id[1], handlers, processor)
        for p, id in no_c.items()
    }
    to_write["center"] = handlers.player_handler.get_castle(player_id)

    return player_id, to_write


def init_regions(handlers: HandlerContainer, processor: RFIDProcessor):
    rfids = []
    for n in handlers.config.regions.names:
        id = regions.new_region(handlers, n)
        tag = processor.encode_rfid(id, "region", n)
        rfids.append(tag)
        handlers.rfid_handler.add(id, rfid=tag)
    return rfids
