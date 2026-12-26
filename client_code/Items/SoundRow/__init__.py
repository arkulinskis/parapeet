from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import SoundRowTemplate
from ... import pocket


class SoundRow(SoundRowTemplate):
    """One sentence at three speeds. item = a street.SOUNDS entry + lang. The street line is how it would be written; the
    list says which sounds go."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.text_label.text = i["full"]
        self.street_label.text = "%s   [%s]" % (i["street"], i["ipa"])
        self.en_label.text = i["en"]
        for l in (self.text_label, self.street_label):
            anvil.js.get_dom_node(l).setAttribute("lang", i["lang"])
        ul = self.dom_nodes["drops"]
        for what, why in i["drops"]:
            li, b = window.document.createElement("li"), window.document.createElement("b")
            b.textContent = what
            li.appendChild(b)
            li.appendChild(window.document.createTextNode(" " + why))
            ul.appendChild(li)

    def pick(self, event):
        v = event.currentTarget.getAttribute("data-v")
        for k, b in (("slow", self.b_slow), ("normal", self.b_normal), ("street", self.b_street)):
            b.classes["on"] = k == v
        self.row.classes["is-street"] = v == "street"
        pocket.clip(self.item["lang"], "sounds", "s:%s:%s" % (self.item["id"], v), self._after)

    def _after(self, result):
        if result not in ("ok", "silent", "stopped"):
            self.street_label.text = "The recording didn't load. Check your connection, or save the pocket pack first."
