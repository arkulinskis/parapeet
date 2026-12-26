from anvil import *
import anvil.js

from ._anvil_designer import SetRowTemplate
from ... import router, state


class SetRow(SetRowTemplate):
    """One phrase you can hear answers to. item = {key, text, en, lang, best (0..3 or None)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i = self.item
        self.text_label.text, self.en_label.text = i["text"], i["en"]
        anvil.js.get_dom_node(self.text_label).setAttribute("lang", i["lang"])
        state.set_attr(self.link, "href", router.href("replies", i["key"]))
        self.score.visible = i.get("best") is not None
        self.score.text = "%s of 3 caught" % i.get("best")
