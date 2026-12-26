from anvil import *
import anvil.js

from ._anvil_designer import TravelRowTemplate
from ... import langs, pocket, pp, router, state


class TravelRow(TravelRowTemplate):
    """One travel phrase. item = {it: pocket.item(...), answers: bool, known: bool or None}. Listen, Show it big, Their
    answer and Postcard act here; "I know it" raises x-known on the panel with the travel id and on=True/False."""

    def __init__(self, **properties):
        super().__init__(**properties)
        it = self.item["it"]
        self.text_label.text, self.en_label.text = pp.nb(it["text"]), it["en"]
        anvil.js.get_dom_node(self.text_label).setAttribute("lang", it["lang"])
        self.reg_label.text = langs.register_text(it["reg"], it["lang"])
        self.reg_label.visible = bool(it["reg"])
        self.answer_button.visible = bool(self.item.get("answers"))
        self.card_button.visible = not state.offline()
        self.known_button.visible = self.item.get("known") is not None
        self._draw()

    def _draw(self):
        on = bool(self.item.get("known"))
        self.row.classes["is-known"] = on
        self.known_button.role = ["btn", "btn-sm", "ic-check"] + (["on"] if on else [])
        anvil.js.get_dom_node(self.known_button).setAttribute("aria-pressed", "true" if on else "false")

    @handle("listen_button", "click")
    def listen_button_click(self, **event_args):
        pocket.speak(self.item["it"])

    @handle("big_button", "click")
    def big_button_click(self, **event_args):
        router.go("big", self.item["it"]["lang"], self.item["it"]["ref"])

    @handle("answer_button", "click")
    def answer_button_click(self, **event_args):
        router.go("replies", self.item["it"]["ref"].rstrip("~"))

    @handle("card_button", "click")
    def card_button_click(self, **event_args):
        router.go("card", "new", self.item["it"]["lang"], self.item["it"]["ref"])

    @handle("known_button", "click")
    def known_button_click(self, **event_args):
        self.item["known"] = not self.item.get("known")
        self._draw()
        self.parent.raise_event("x-known", tid=self.item["it"]["ref"].rstrip("~"), on=self.item["known"])
