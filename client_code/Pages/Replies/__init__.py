from anvil import *

from ._anvil_designer import RepliesTemplate
from ... import lifetime, pocket, router, state


class Replies(RepliesTemplate):
    """#replies: the phrases with likely answers. #replies/<ref>: the drill for one ("station" or "12-Boss"); a third part
    "card" makes the back link return to that phrase's card."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.lang = state.lang()
        self.sets = [k for k in pocket.reply_sets(self.lang) if self._item(k)]
        key = str(args[0]).rstrip("~") if args else ""
        answers = pocket.replies(key, self.lang) if key else []
        it = self._item(key) if answers else None
        self.drill_part.visible = bool(it)
        self.list_part.visible = not it
        self.next_set.visible = False
        self.missing.visible = bool(key and not it)
        if it:
            self.key = key
            if len(args) > 1 and "-" in key:
                n, mood = key.split("-", 1)
                state.set_attr(self.back, "href", router.href("practice", n, mood.lower()))
                self.dom_nodes["back_text"].textContent = "Back to the card"
            self.drill.load(key, it, answers)
            return
        best = state.store_json("replies_done", {}) or {}
        self.sets_panel.items = [dict(self._row(k), best=best.get("%s:%s" % (self.lang, k))) for k in self.sets]
        n = pocket.extras(self.lang)["locked"]["replies"]
        self.more.visible = bool(n and lifetime.gate_on())
        self.more_text.text = "%d more answer set%s in the one-time unlock." % (n, "" if n == 1 else "s")

    def _item(self, key):
        try:
            return pocket.item(key, self.lang)
        except Exception as e:
            print("reply set %s: %r" % (key, e))
            return None

    def _row(self, key):
        it = self._item(key) or {}
        return {"key": key, "text": it.get("text") or "", "en": it.get("en") or "", "lang": self.lang}

    @handle("drill", "finished")
    def drill_finished(self, **event_args):
        self.next_set.visible = len(self.sets) > 1

    @handle("next_set", "click")
    def next_set_click(self, **event_args):
        i = self.sets.index(self.key) if self.key in self.sets else -1
        router.go("replies", self.sets[(i + 1) % len(self.sets)])

    @handle("more_button", "click")
    def more_button_click(self, **event_args):
        lifetime.offer("More answer sets")
