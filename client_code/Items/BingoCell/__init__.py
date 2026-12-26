from anvil import *
import anvil.js

from ._anvil_designer import BingoCellTemplate
from ... import pp


class BingoCell(BingoCellTemplate):
    """One bingo square. item = {n, text, en, lang, on, line}. A tap raises x-tick on the panel."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.text_label.text, self.en_label.text = pp.nb(i["text"]), i["en"]
        anvil.js.get_dom_node(self.text_label).setAttribute("lang", i["lang"])
        self.cell.classes["on"] = i["on"]
        self.cell.classes["line"] = i["line"]
        anvil.js.get_dom_node(self.cell).setAttribute("aria-pressed", "true" if i["on"] else "false")

    def toggle(self, event):
        self.parent.raise_event("x-tick", n=self.item["n"])
