from anvil import *

from ._anvil_designer import SpokenMilesTemplate
from ... import game, langs, state, trip

NEEDED = 50


def learned(lang):
    """Phrases met in this language: cards practised in the phrasebook and lessons, plus travel phrases marked known."""
    prefix = "" if lang == langs.DEFAULT else lang + ":"
    n = 0
    for k, m in game.progress()["mastery"].items():
        mine = k.startswith(prefix) if prefix else k[:1].isdigit()
        if mine and (int(m.get("s") or 0) >= 1 or m.get("k") or m.get("v")):
            n += 1
    return n + len(trip.known(lang))


class SpokenMiles(SpokenMilesTemplate):
    """After 50 phrases in one language: lesson 1 of the same language on Spoken Miles, the maker's own audio course. An
    ordinary link with nothing about the learner in it; shown until it's closed or followed, then never again."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.lang = state.lang()
        seen = state.store_json("miles_seen", {}) or {}
        n = 0 if seen.get(self.lang) or state.offline() else learned(self.lang)
        self.box.visible = n >= NEEDED
        if self.box.visible:
            name = langs.name(self.lang)
            self.head.text = "%d %s phrases. Next step: whole conversations." % (n, name)
            self.body.text = ("Spoken Miles is an audio course by the same maker, for the car or a walk. %s lesson 1 is free with an "
                              "account there." % name)

    def _done(self):
        seen = state.store_json("miles_seen", {}) or {}
        seen[self.lang] = True
        state.store_json_set("miles_seen", seen)
        self.box.visible = False

    def go_click(self, event):
        self._done()

    def close_click(self, event):
        self._done()
