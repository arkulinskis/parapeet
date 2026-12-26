from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import BigTemplate
from ... import langs, pocket, pp, router, state


class Big(BigTemplate):
    """#big/<lang>/<ref>: one phrase as large as the screen allows, black on white in both themes, for showing to somebody
    when speaking fails. Turn = sideways without turning on the phone's own rotation; Face them = upside down for the
    person across the counter. The screen stays on. Shows the phrase and its register, nothing about you."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.lang = langs.valid(args[0]) if args else state.lang()
        self.turned = self.flipped = False
        self.it: dict = {}
        self._fit = anvil.js.report_exceptions(self._resize)
        try:
            self.it = pocket.item(args[1] if len(args) > 1 else "", self.lang) or {}
        except Exception as e:
            print("big: %r" % (e,))
        self._draw()

    def _draw(self):
        node = self.dom_nodes["text"]
        if not self.it:
            node.textContent = "This phrase can't be shown."
            self.reg.text = "Go back and pick another one."
            for b in (self.turn_button, self.flip_button, self.listen_button, self.to_button):
                b.visible = False
            return
        node.textContent = self.it["text"]
        node.setAttribute("lang", self.lang)
        self.reg.text = langs.register_text(self.it["reg"], self.lang)
        self.reg.visible = bool(self.it["reg"])
        other = self._other()
        self.to_button.visible = bool(other)
        self.to_button.text = "To a stranger" if self.it["ref"].endswith("~") else "To a friend"
        self.listen_button.visible = self.it["voice"] == "fr" or bool(pp.PP.hasExactVoice(self.it["voice"]))

    def _other(self):
        """The same travel phrase for the other listener, or None."""
        k = pocket.parse(self.it["ref"])
        if not k or k[0] != "travel":
            return None
        ref = k[1] if k[2] else k[1] + "~"
        o = pocket.item(ref, self.lang)
        return o if o and o["ref"] == ref else None

    def _resize(self, event=None):
        """After the page is laid out: the biggest size that fits."""
        node = self.dom_nodes["text"]
        window.requestAnimationFrame(lambda *a: pp.PP.fit(node, 26, 240))

    @handle("", "show")
    def form_show(self, **event_args):
        window.addEventListener("resize", self._fit)
        pp.wake(True)
        self._resize()

    @handle("", "hide")
    def form_hide(self, **event_args):
        window.removeEventListener("resize", self._fit)
        pp.wake(False)
        pp.stop()
        pp.PP.full(False)

    @handle("turn_button", "click")
    def turn_button_click(self, **event_args):
        self.turned = not self.turned
        self.screen.classes["turned"] = self.turned
        pp.PP.full(self.turned)
        self._resize()

    @handle("flip_button", "click")
    def flip_button_click(self, **event_args):
        self.flipped = not self.flipped
        self.screen.classes["flipped"] = self.flipped
        self.flip_button.text = "Face me" if self.flipped else "Face them"

    @handle("listen_button", "click")
    def listen_button_click(self, **event_args):
        pocket.speak(self.it)

    @handle("to_button", "click")
    def to_button_click(self, **event_args):
        self.it = self._other() or self.it
        router.replace("big", self.lang, self.it["ref"])
        self._draw()
        self._resize()

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        k = pocket.parse(self.it["ref"]) if self.it else None
        if k and k[0] == "library" and not state.offline():
            router.go("practice", k[1], k[2].lower())
        elif k and k[0] == "qc":
            router.go("quebec")
        else:
            router.go("pocket")
