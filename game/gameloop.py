from engine.core.config import load_config
from game.context import GameContext
from game.states.farm import Farm
from game.states.modeselect import ModeSelect
from game.states.startmenu import StartMenu
from game.states.testing import Testing
from game.states.displaytags import ShowTags
from game.states.battle import Battle
from game.states.selectorerror import SelectError
from game.states.playerinit import PlayerInit
from game.states.turnscreen import TurnScreen
from game.states.setupscreen import SetupScreen
from game.states.raid import Raid
from game.states.deposit import Deposit
from game.states.win import Win
from game.stateselector import StateSelector
from engine.systems import rfid, checkwin, inits
from engine.core.container import HandlerContainer
import engine.core.entity as Entity
import time, gc


class Game:
    def __init__(self, ctx: GameContext) -> None:
        self.ctx = ctx
        self.round = 0
        self.turn = 0
        self.player_order = []
        self.running = True
        self.started = False
        self.last_state = "start_menu"
        self.state = "start_menu"
        self.states = {
            "start_menu": self.start_menu,
            "mode_select": self.mode_select,
            "testing": self.testing,
            "display_rfids": self.display_rfids,
            "battle": self.battle,
            "selector_error": self.selector_error,
            "farm": self.farm,
            "skip": self.skip,
            "start_game": self.start_game,
            "turn_screen": self.turn_screen,  # these two dont really need to be here, but why not
            "setup_screen": self.setup_screen,
            "raid": self.raid,
            "deposit": self.deposit,
            "win": self.win,
        }
        self.ids = {}
        self.state_selector = StateSelector(ctx)
        self.error = None
        self.winner = None
        self.unit_actions = {}

    def set_state(self, state):
        self.last_state = self.state
        self.state = state

    def go_back_state(self):
        # don't set last state to avoid getting into a circle
        self.state = self.last_state

    def start_menu(self):
        s = StartMenu(self.ctx)
        s.run()
        self.set_state("mode_select")

    def mode_select(self):
        s = ModeSelect(self.ctx)
        mode = s.run()
        if mode == "4 player":
            self.ctx.engine_config = load_config()
            self.set_state("start_game")
        elif mode == "2 player":
            self.ctx.engine_config = load_config("two_player")
            self.set_state("start_game")
        elif mode == "back":
            self.go_back_state()
        elif mode == "test1":
            self.set_state("display_rfids")
        else:
            self.set_state("testing")

    def testing(self):
        s = Testing(self.ctx)
        s.run()
        self.go_back_state()

    def display_rfids(self):
        s = ShowTags(self.ctx)
        s.run()
        self.set_state("mode_select")

    def battle(self):
        s = Battle(self.ids, self.ctx)
        s.run()

    def selector_error(self):
        s = SelectError(self.error, self.ctx)
        s.run()

    def farm(self):
        s = Farm(self.player_order[self.turn], self.ids, self.ctx)
        s.run()

    def skip(self):
        pass

    def turn_screen(self):
        player_id = self.player_order[self.turn]
        s = TurnScreen(player_id, self.round, self.ctx)
        s.run()

    def setup_screen(self):
        s = SetupScreen(len(self.player_order) + 1, self.ctx)
        s.run()

    def raid(self):
        s = Raid(self.ids["center"], self.player_order[self.turn], self.ctx)
        s.run()

    def deposit(self):
        s = Deposit(self.ids, self.ctx)
        s.run()

    def win(self):
        s = Win(self.winner, self.ctx)
        s.run()
        self.started = False
        self.set_state("mode_select")

    def process_unit_actions(self, ids):
        if not self.unit_actions:
            player_id = self.player_order[self.turn]
            units = self.ctx.handlers.player_handler.get_units(player_id)

            self.unit_actions = {
                u: self.ctx.engine_config.player.actions_per_unit for u in units
            }

        units = [u for p, u in ids.items() if p != "center"]
        to_sub = []
        for u in units:
            energy = self.unit_actions.get(u)
            if energy is not None:
                if energy - 1 < 0:
                    return False
                else:
                    to_sub.append(u)
        for u in to_sub:
            self.unit_actions[u] -= 1
        return True

    def start_game(self):
        # init players, set player order, etc
        Entity.reset()
        self.player_order = []
        self.turn = 0
        self.round = 0
        self.ctx.handlers = HandlerContainer(self.ctx.engine_config)
        gc.collect()
        inits.init_regions(self.ctx.handlers, self.ctx.rfid_processor)
        done = False
        while not done and len(self.player_order) < self.ctx.engine_config.player.count:
            self.setup_screen()
            while True:
                self.ctx.buttons.update(time.ticks_ms())
                if self.ctx.buttons.is_pressed("a"):
                    break
                elif self.ctx.buttons.is_pressed("b") and len(self.player_order) > 0:
                    done = True
                    break
                time.sleep_ms(1)
            if not done:
                try:
                    ids = self.ctx.rfid_processor.poll_all()
                except ValueError:
                    self.error = "scan failed,\ntry again"
                    self.selector_error()
                    continue
                err = self.state_selector.verify_player_init(ids, self.player_order)
                if err is not None:
                    self.error = err
                    self.selector_error()
                else:
                    s = PlayerInit(ids, self.ctx)
                    player_id, to_write = s.run()

                    # to make pyright happy
                    if to_write is None:
                        raise ValueError("initplayer state failed")

                    for p, id in to_write.items():
                        written = False
                        tag = self.ctx.handlers.rfid_handler.get(id)
                        while not written:
                            try:
                                if not self.ctx.rfid_processor.write_position(p, tag):
                                    self.error = (
                                        f"write failed\non spot {p},\ntry again"
                                    )
                                    self.selector_error()
                                else:
                                    written = True
                            except ValueError:
                                self.error = f"write failed\non spot {p},\ntry again"
                                self.selector_error()
                    self.player_order.append(player_id)

        self.started = True

    def advance_turn(self):
        self.turn += 1
        self.unit_actions.clear()
        if self.turn == len(self.player_order):
            self.turn = 0
            self.round += 1
            if self.check_win():
                self.set_state("win")

    def check_win(self):
        winner = checkwin.check_win(self.player_order, self.ctx.handlers)
        if winner is not None:
            self.set_state("win")
            region = self.ctx.handlers.player_handler.get_region(winner)
            self.winner = self.ctx.handlers.region_handler.get_name(region)
            return True
        elif self.round == self.ctx.engine_config.game.max_rounds:
            self.winner = "volcano"
            return True
        return False

    def loop(self):
        while self.running:
            # still need to figure out logic for how to advance a turn. i think use b to end turn
            if self.started:
                self.turn_screen()
            while self.started:
                self.ctx.buttons.update(time.ticks_ms())
                if self.ctx.buttons.is_pressed("a"):
                    try:
                        self.ids = rfid.get_ids_from_scanners(
                            self.ctx.scanners,
                            self.ctx.rfid_processor,
                            self.ctx.handlers,
                        )
                    except ValueError:
                        self.error = "scan failed,\ntry again"
                        self.set_state("selector_error")
                        break
                    s = self.state_selector.select(
                        self.player_order[self.turn], self.ids
                    )
                    self.set_state(s.type)
                    if s.error is not None:
                        self.error = s.error
                        self.set_state("selector_error")
                    elif not self.process_unit_actions(self.ids):
                        self.error = f"units can only\nplay {self.ctx.engine_config.player.actions_per_unit} action(s)"
                        self.set_state("selector_error")
                    break
                if self.ctx.buttons.is_pressed("b"):
                    self.set_state("skip")
                    self.advance_turn()
                    break
                time.sleep_ms(1)
            self.states[self.state]()
            time.sleep_ms(1)
