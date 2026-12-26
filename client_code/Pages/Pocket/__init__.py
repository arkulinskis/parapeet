from anvil import *
import anvil.server

from ._anvil_designer import PocketTemplate
from ... import langs, lifetime, pocket, router, state, trip
from ... import pocket_data as D


class Pocket(PocketTemplate):
    """#pocket[/<place>]: the offline pocket pack. 48 travel phrases to browse; "Save it" keeps them with their sound, the
    answers and the three-speed clips in this browser (pp-pocket.js, IndexedDB). With no network this is the page the
    app opens. The whole phrasebook on the device is part of the one-time unlock (checked on the server)."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.lang, self.friend = state.lang(), False
        self.packs = pocket.packs()
        if state.offline() and self.packs and self.lang not in self.packs:
            self.lang = list(self.packs.keys())[0]  # opened on the plane in another language: show the one that's saved
        places = [k for k, _, _ in D.PLACES]
        self.place = args[0] if args and args[0] in places else "all"
        self.place_panel.add_event_handler("x-chip", self._pick)
        self.rows_panel.add_event_handler("x-known", self._known)
        self.dom_nodes["title"].textContent = "Your %s pocket pack" % langs.name(self.lang)
        self._pack()
        self._rows()

    def _pack(self):
        p, off = self.packs.get(self.lang), state.offline()
        self.save_button.visible = not off
        self.delete_button.visible = bool(p)
        self.save_button.text = "Save it again" if p else "Save it on this device"
        self.save_button.role = ["btn", "ic-refresh"] if p else ["btn", "btn-lg", "btn-primary", "ic-download"]
        if p:
            self.pack_state.text = "On this device"
            self.pack_info.text = "%s · %d recordings · saved %s" % (pocket.size_text(p["bytes"]), p["clips"], state.short_date(p["saved"]))
        else:
            self.pack_state.text = "Not on this device" if off else "Not saved yet"
            self.pack_info.text = ("The phrases are here to read. The sound needs the pack, saved while you're connected." if off else
                                   "About 1.7 MB. Do it on Wi-Fi, before you go.")
        others = [langs.name(c) for c in self.packs if c != self.lang]
        self.other_packs.text = "Also saved: %s" % ", ".join(others)
        self.other_packs.visible = bool(others)
        self.full_button.visible = not off and bool(state.me())
        self.full_button.text = "Save the whole phrasebook too" + (" (Lifetime)" if lifetime.badge() else "")

    def _rows(self):
        self.place_panel.items = ([{"text": "All", "value": "all", "kind": "who", "on": self.place == "all"}]
                                  + [{"text": label, "value": k, "kind": "who", "icon": ic, "on": k == self.place} for k, label, ic in D.PLACES])
        known = trip.known(self.lang)
        self.to_stranger.role = ["seg"] if self.friend else ["seg", "on"]
        self.to_friend.role = ["seg", "on"] if self.friend else ["seg"]
        rows = []
        for p in D.TRAVEL:
            if self.place in ("all", p["place"]):
                rows.append({"it": pocket.from_travel(p, self.lang, self.friend), "answers": bool(pocket.replies(p["id"], self.lang)),
                             "known": p["id"] in known})
        if state.offline() and self.place == "all":
            for p in pocket.library_offline(self.lang):
                rows.append({"it": pocket.from_library(p, "Basic", self.lang), "answers": bool(pocket.replies("%d-Basic" % p["id"], self.lang)), "known": None})
        self.rows_panel.items = rows

    def _pick(self, value=None, **event_args):
        self.place = value
        router.replace("pocket", "" if value == "all" else value)
        self._rows()

    @handle("to_stranger", "click")
    def to_stranger_click(self, **event_args):
        self.friend = False
        self._rows()

    @handle("to_friend", "click")
    def to_friend_click(self, **event_args):
        self.friend = True
        self._rows()

    def _known(self, tid=None, on=False, **event_args):
        if not trip.set_known(self.lang, tid, on):
            state.toast("Kept in this browser. It joins your account when the connection is back.")

    # ---- save and delete
    def _save(self, full):
        btn = self.full_button if full else self.save_button
        btn.enabled = False
        self.pack_state.text = "Saving..."
        try:
            r = pocket.save_pack(self.lang, full, self._tell)
        except anvil.server.AppOfflineError:
            r = {"ok": False, "error": "download"}
        finally:
            btn.enabled = True
        self.packs = pocket.packs()
        self._pack()
        if r["ok"]:
            state.toast("Saved: %s. Try it in flight mode." % pocket.size_text(r["bytes"]), "ok")
        elif r["error"] == "locked":
            lifetime.offer("The full offline pack")
        else:
            state.toast({"full": "This device has no room left for it. Free some space and try again.",
                         "no storage": "This browser doesn't let apps keep files. A private window can be the reason."}.get(
                r["error"], "The download stopped. Check your connection and try again."), "error")

    def _tell(self, text):
        self.pack_info.text = text

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self._save(False)

    @handle("full_button", "click")
    def full_button_click(self, **event_args):
        if lifetime.gate("The full offline pack"):
            self._save(True)

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        if confirm("The sound is removed from this device. You can save it again any time you're connected.", title="Delete the pack?",
                   buttons=[("Keep it", False), ("Delete it", True)], role="app-dialog"):
            from ... import pp
            pp.PP.packDelete(self.lang)
            self.packs = pocket.packs()
            self._pack()
            state.toast("Deleted from this device.", "ok")

    @handle("", "hide")
    def form_hide(self, **event_args):
        from ... import pp
        pp.stop()
