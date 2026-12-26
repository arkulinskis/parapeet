from anvil import *
import anvil.js

from ._anvil_designer import QuebecRowTemplate
from ... import pocket, pp, quebec, router, state, tones


class QuebecRow(QuebecRowTemplate):
    """One Québec phrase: item = a quebec.FREE entry (or an uploaded one) + voice: True when this device has a Québec
    voice."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        t = tones.TONES[i["mood"]]
        self.icon.classes.add("ic-" + t["icon"])
        anvil.js.get_dom_node(self).style.setProperty("--tone", t["colour"])
        self.mood_label.text = "%s mood" % t["label"]
        self.text_label.text, self.en_label.text = pp.nb(i["text"]), i["en"]
        anvil.js.get_dom_node(self.text_label).setAttribute("lang", "fr-CA")
        self.reg_label.text = quebec.REG[i["reg"]]
        self.reg_label.role = ["pn-reg", "is-" + i["reg"]]
        self.note_label.text = i["note"]
        self.dom_nodes["std"].textContent = i["std"]
        self.src_link.visible = bool(i.get("src"))
        if i.get("src"):
            state.set_attr(self.src_link, "href", i["src"])
        self.listen_button.visible = bool(i.get("voice"))
        self.card_button.visible = not state.offline()

    @handle("listen_button", "click")
    def listen_button_click(self, **event_args):
        pocket.speak(pocket.from_quebec(self.item))

    @handle("big_button", "click")
    def big_button_click(self, **event_args):
        router.go("big", "fr", "qc." + self.item["id"])

    @handle("card_button", "click")
    def card_button_click(self, **event_args):
        router.go("card", "new", "fr", "qc." + self.item["id"])
