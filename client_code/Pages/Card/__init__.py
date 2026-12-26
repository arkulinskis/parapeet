import re

from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import CardTemplate
from ... import langs, pocket, pp, state, tones

FROM_MAX, NOTE_MAX = 24, 140
_LINK = re.compile(r"(\b\w+://\S*|\bwww\.\S*|\b[\w\-]+(\.[\w\-]+)*\.(com|net|org|io|co|app|ru|xyz|info|biz|link|top|site|shop|me|ly|gg)\b\S*|\S+@\S+)", re.I)


def clean(text, limit):
    """What a stranger may read from a link: one line of plain text, no web or email address, at most `limit` letters."""
    s = "".join(c if c >= " " else " " for c in str(text or ""))
    return " ".join(_LINK.sub(" ", s).split())[:limit].strip()


class Card(CardTemplate):
    """#card/new/<lang>/<ref> writes a postcard; #card/<lang>/<ref>/<from>/<note> is what the friend opens (signed out).
    The link holds the phrase's reference and the two things the sender typed, nothing else: no name from the account,
    no email. "-" stands for an empty name. Texts are shown as Label text only."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.writing = bool(args) and args[0] == "new"
        rest = list(args[1:] if self.writing else args)
        self.lang = langs.valid(rest[0]) if rest else state.lang()
        self.it: dict = {}
        try:
            self.it = pocket.item(rest[1] if len(rest) > 1 else "", self.lang) or {}
        except Exception as e:
            print("card: %r" % (e,))
        self.write_part.visible = self.writing and bool(self.it)
        self.read_part.visible = not self.write_part.visible
        self.post.visible = bool(self.it)
        if not self.it:
            self.dom_nodes["read_head"].textContent = "This postcard got lost"
            self.read_text.text = "The link is incomplete, or the phrase isn't there any more. Ask for it again, or look around:"
            return
        it = self.it
        self.text_label.text, self.en_label.text = it["text"], it["en"]
        anvil.js.get_dom_node(self.text_label).setAttribute("lang", self.lang)
        reg = langs.register_text(it["reg"], self.lang)
        self.reg_label.text = " · ".join([x for x in (langs.name(self.lang), tones.label(it["mood"]) if it["mood"] != "Basic" else "", reg) if x])
        anvil.js.get_dom_node(self.post).style.setProperty("--tone", tones.TONES[it["mood"]]["colour"])
        self.play_button.visible = it["voice"] == "fr" or bool(pp.PP.hasExactVoice(it["voice"]))
        if self.writing:
            for box, n in ((self.from_box, FROM_MAX), (self.note_box, NOTE_MAX)):
                node = anvil.js.get_dom_node(box)
                node = node if str(node.tagName).upper() in ("INPUT", "TEXTAREA") else node.querySelector("input, textarea")
                if node is not None:
                    node.setAttribute("maxlength", str(n))
            node = anvil.js.get_dom_node(self.link_box)
            node.setAttribute("readonly", "readonly")
            node.setAttribute("aria-label", "The postcard's link")
            self._preview()
        else:
            sender = clean(rest[2] if len(rest) > 2 else "", FROM_MAX)
            sender = "" if sender == "-" else sender
            self._show(sender, clean(rest[3] if len(rest) > 3 else "", NOTE_MAX))
            self.dom_nodes["read_head"].textContent = "%s sent you a phrase" % sender if sender else "Somebody sent you a phrase"
            self.read_text.text = ("Tap Hear it, then try saying it back. In Parapeet every phrase comes in ten moods, from your boss to your "
                                   "lover. Free, no account needed.")

    def _show(self, sender, note):
        self.from_label.text = sender
        self.note_label.text = note
        self.note_label.visible = bool(note)
        self.from_label.visible = bool(sender)

    def _link(self):
        sender, note = clean(self.from_box.text, FROM_MAX), clean(self.note_box.text, NOTE_MAX)
        args = ["card", self.lang, self.it["ref"]]
        if sender or note:
            args.append(sender or "-")
        if note:
            args.append(note)
        base = window.location.origin + window.location.pathname
        return base + "#" + "/".join([window.encodeURIComponent(a) for a in args])

    def _preview(self):
        raw = self.note_box.text or ""
        sender, note = clean(self.from_box.text, FROM_MAX), clean(raw, NOTE_MAX)
        self._show(sender, note)
        self.left_label.text = "%d of %d letters%s" % (len(raw), NOTE_MAX, " · web and email addresses are left out" if _LINK.search(raw + " " + (self.from_box.text or "")) else "")
        self.link_box.text = self._link()
        state.set_attr(self.look, "href", self._link())

    @handle("from_box", "change")
    def from_box_change(self, **event_args):
        self._preview()

    @handle("note_box", "change")
    def note_box_change(self, **event_args):
        self._preview()

    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        pocket.speak(self.it)

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        r = pp.PP.share("A phrase for you", self.it["text"], self._link())
        if r == "copied":
            state.toast("Link copied. Paste it in a message.", "ok")
        elif r == "failed":
            state.toast("Copy the link in the box below.", "error")

    @handle("", "hide")
    def form_hide(self, **event_args):
        pp.stop()
