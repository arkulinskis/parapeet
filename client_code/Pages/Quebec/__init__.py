from anvil import *

from ._anvil_designer import QuebecTemplate
from ... import lifetime, pocket, pp, quebec, router, state


class Quebec(QuebecTemplate):
    """#quebec[/<register>]: Québec expressions with who they suit. 15 ship with the app; the larger pack is uploaded by
    the admin (server Extras.py) and shows as a count until the one-time unlock. There is no Québec recording: Listen
    appears only when this device has a Canadian French voice."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.reg = args[0] if args and args[0] in quebec.REG else "all"
        self.dom_nodes["tu_note"].textContent = quebec.TU_NOTE
        state.set_attr(self.tu_src, "href", quebec.TU_SRC)
        self.reg_panel.add_event_handler("x-chip", self._pick)
        self.voice = bool(pp.PP.hasExactVoice(pocket.QC_VOICE))
        self.voice_note.text = ("Listen uses your device's Canadian French voice." if self.voice else
                                "This device has no Canadian French voice, so there is no Listen button: a voice from France would teach you the wrong accent.")
        n = pocket.extras("fr")["locked"]["quebec"]
        self.more.visible = bool(n and lifetime.gate_on())
        self.more_text.text = "%d more expression%s in the one-time unlock, each with when to use it." % (n, "" if n == 1 else "s")
        self._draw()

    def _draw(self):
        names = [("all", "All")] + [(k, {"anyone": "Fine with anyone", "relaxed": "With friends", "hear": "Understand, don't say"}[k]) for k in ("anyone", "relaxed", "hear")]
        self.reg_panel.items = [{"text": t, "value": k, "kind": "who", "on": k == self.reg} for k, t in names]
        self.rows_panel.items = [dict(q, voice=self.voice) for q in pocket.quebec_items() if self.reg in ("all", q["reg"])]

    def _pick(self, value=None, **event_args):
        self.reg = value
        router.replace("quebec", "" if value == "all" else value)
        self._draw()

    @handle("more_button", "click")
    def more_button_click(self, **event_args):
        lifetime.offer("The large Québec pack")

    @handle("", "hide")
    def form_hide(self, **event_args):
        pp.stop()
