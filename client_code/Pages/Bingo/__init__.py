from anvil import *

from ._anvil_designer import BingoTemplate
from ... import langs, plan, pp, quebec, router, state, trip
from ... import pocket_data as D

LINES = ([[r * 4 + c for c in range(4)] for r in range(4)] + [[r * 4 + c for r in range(4)] for c in range(4)]
         + [[0, 5, 10, 15], [3, 6, 9, 12]])


def card(code):
    """The 16 squares of a card: [[text, English]]."""
    if code == "qc":
        return [[q["text"], q["en"]] for q in quebec.FREE] + [["Tu viens d'où ?", "Where are you from? (tu, from a stranger)"]]
    return D.HEARD[code]


class Bingo(BingoTemplate):
    """#bingo[/<fr|es|it|qc>]: tick what you really heard. Personal: kept with the trip (trip.py), no place, no time."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.code = args[0] if args and args[0] in plan.CARDS else state.lang()
        self.card_panel.add_event_handler("x-chip", self._card)
        self.cells_panel.add_event_handler("x-tick", self._tick)
        self._draw()

    def _full(self):
        on = set(int(x) for x in trip.ticks(self.code))
        return on, [line for line in LINES if all(n in on for n in line)]

    def _draw(self):
        self.card_panel.items = [{"text": "Québec" if c == "qc" else langs.name(c), "value": c, "kind": "who", "on": c == self.code} for c in plan.CARDS]
        on, full = self._full()
        lit = set(n for line in full for n in line)
        self.cells_panel.items = [{"n": n, "text": t, "en": e, "lang": "fr" if self.code == "qc" else self.code, "on": n in on, "line": n in lit}
                                  for n, (t, e) in enumerate(card(self.code))]
        self.score.text = "%d of 16 heard%s" % (len(on), " · full card!" if len(on) == 16 else " · %s" % state.plural(len(full), "line") if full else "")
        self.clear_button.visible = bool(on)

    def _card(self, value=None, **event_args):
        self.code = value
        router.replace("bingo", value)
        self._draw()

    def _tick(self, n=0, **event_args):
        ticks = list(trip.ticks(self.code))
        before = len(self._full()[1])
        if str(n) in ticks:
            ticks.remove(str(n))
        else:
            ticks.append(str(n))
        kept = trip.set_ticks(self.code, ticks)
        after = len(self._full()[1])
        self._draw()
        if after > before:
            pp.sfx("done")
            pp.confetti()
            state.toast("Bingo! Your ears are in." if len(ticks) < 16 else "Full card. You heard it all.", "ok")
        else:
            pp.sfx("seed")
        if not kept:
            state.toast("Kept in this browser. It joins your account when the connection is back.")

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        if confirm("All ticks on this card go.", title="Start a new card?", buttons=[("Keep it", False), ("New card", True)], role="app-dialog"):
            trip.set_ticks(self.code, [])
            self._draw()
