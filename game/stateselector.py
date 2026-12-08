from game.context import GameContext


class SelectorReturn:
    def __init__(self, type, error=None) -> None:
        self.type = type
        self.error = error


class StateSelector:
    def __init__(self, ctx: GameContext) -> None:
        self.ctx = ctx

    def verify_player_init(self, rfids, p_order):
        center = rfids.get("center")
        if center is None:
            return "no piece\nin center"

        if center[1] != "castle":
            return "center piece\nmust be castle"

        region = self.ctx.handlers.region_handler.get_id(center[2])
        if region is None:
            return "bad region id\ntry again"
        if self.ctx.handlers.player_handler.get_player_from_region(region) is not None:
            return "region already\nassigned"
        if self.ctx.engine_config.player.count == 2 and len(p_order) > 0:
            other_r = self.ctx.handlers.player_handler.get_region(p_order[0])
            d = self.ctx.handlers.region_handler.get_adjacency(other_r, region)
            if d != "diagonal":
                return "in two player\nmode, players\nmust be\ndiagonal"

        no_c = [id for p, id in rfids.items() if p != "center"]

        if len(no_c) != self.ctx.engine_config.player.units:
            return f"must place {self.ctx.engine_config.player.units}\nnon-center units"

        for u in no_c:
            if self.ctx.handlers.rfid_handler.get(u[0]) is not None:
                return "peice already\nin use"

            # there are some names that break this, but i doubt it will be a problem
            if getattr(self.ctx.engine_config.unit, u[1], None) is None:
                return "unit not recognized\ntry again"

            if u[2] != center[2]:
                return "unit region must\nmatch center\nregion"

        return None

    def non_center_by_player(self, no_c):
        s: dict[int | str, list] = {}
        for id in no_c:
            player_id = self.ctx.handlers.player_handler.get_player_from_id(id)["owner"]
            if player_id is not None:
                s.setdefault(player_id, [])
                s[player_id].append(id)

        return s

    def process_center(self, ids):
        center = ids.get("center")
        if center is None:
            return None, "empty", None
        player_info = self.ctx.handlers.player_handler.get_player_from_id(center)
        if player_info["owner"] is None:
            if self.ctx.handlers.region_handler.get_name(center) is None:
                return None, None, None
            return center, "region", None
        return center, player_info["type"], player_info["owner"]

    def check_types(self, no_c, *types):
        for u in no_c:
            kind = self.ctx.handlers.player_handler.get_player_from_id(u)["type"]
            if kind not in types:
                return False
        return True

    def check_regions(self, no_c, *regions):
        for r in no_c:
            region = self.ctx.handlers.region_handler.get_name(r)
            if region not in regions:
                return False
        return True

    def select(self, player_id, ids):
        center, c_type, owner = self.process_center(ids)

        no_c = [id for p, id in ids.items() if p != "center"]
        no_c_by_p = self.non_center_by_player(no_c)

        if c_type == "region":
            if len(no_c_by_p) > 1:
                return SelectorReturn("farm", "can only farm with\none players units")
            elif len(no_c_by_p) == 0:
                return SelectorReturn("farm", "add units to farm")
            elif not self.check_types(no_c, "unit"):
                return SelectorReturn("farm", "can only farm with\nunit type pieces")
            elif no_c_by_p.get(player_id) is None:
                return SelectorReturn("farm", "can only farm\nwith own units")
            return SelectorReturn("farm")
        elif c_type == "castle":
            if len(no_c) <= 0:
                return SelectorReturn("deposit", "must place at\nleast one unit")
            elif len(no_c_by_p) > 1:
                return SelectorReturn("deposit", "can only have\none player's units")
            if no_c_by_p.get(player_id) is None:
                return SelectorReturn(
                    "deposit", "cannot raid/deposit\nwith other\nplayer's units"
                )
            elif owner != player_id:
                if not self.check_types(no_c, "unit"):
                    return SelectorReturn("raid", "can only raid\nwith units")
                if len(no_c) > 1:
                    return SelectorReturn("raid", "can only raid\nwith one unit")
                return SelectorReturn("raid")
            elif not self.check_types(no_c, "unit"):
                return SelectorReturn("deposit", "can only deposit\nwith units")
            return SelectorReturn("deposit")
        elif c_type == "unit":
            return SelectorReturn(None, "remove unit\nfrom center")
        elif c_type == "empty":
            if len(no_c) != 2:
                return SelectorReturn("battle", "can only battle\nwith 2 units")
            elif len(no_c_by_p) != 2:
                return SelectorReturn("battle", "can only battle\nwith 2 players")
            elif not self.check_types(no_c, "unit"):
                return SelectorReturn(
                    "battle", "can only battle\nwith unit type\npieces"
                )
            elif no_c_by_p.get(player_id) is None:
                return SelectorReturn("battle", "active player\nmust be in battle")
            return SelectorReturn("battle")
        return SelectorReturn(None, "unrecognized center")
