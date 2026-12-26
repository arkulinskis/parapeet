from anvil import *

import anvil.media
import anvil.server

from ._anvil_designer import AdminTemplate
from ... import phrases, pocket, state

TABS = ["overview", "feedback", "users", "content"]


class Admin(AdminTemplate):
    """#admin/<tab>: overview numbers, the old feedback inbox, users (admin / active switches) and the phrase library.
    Each tab is its own address, so the browser's back button works."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.tab = args[0] if args and args[0] in TABS else "overview"
        self._filter = "new"
        parts = {"overview": self.overview_part, "feedback": self.feedback_part,
                 "users": self.users_part, "content": self.content_part}
        tabs = {"overview": self.tab_overview, "feedback": self.tab_feedback,
                "users": self.tab_users, "content": self.tab_content}
        for name in TABS:
            parts[name].visible = name == self.tab
            tabs[name].classes["on"] = name == self.tab
        self.overview_sales.visible = self.tab == "overview"
        self.feedback_panel.add_event_handler("x-changed", self._feedback_changed)
        getattr(self, "_" + self.tab)()

    # ---- overview
    def _overview(self):
        d = state.call("admin_overview")
        self.s_users.text, self.s_admins.text = str(d["users"]), str(d["admins"])
        self.s_admins_label.text = "admin" if d["admins"] == 1 else "admins"
        self.s_feedback.text, self.s_phrases.text = str(d["feedback_new"]), str(d["phrases"])
        self.s_learners.text, self.s_lessons.text, self.s_notes.text = str(d["learners"]), str(d["lessons"]), str(d["notes"])

    @handle("lifetime_button", "click")
    def lifetime_button_click(self, **event_args):
        from ...Dialogs.LifetimeSales import LifetimeSales
        alert(LifetimeSales(), buttons=[], role="app-dialog", large=True)

    # ---- feedback
    def _feedback(self):
        d = state.call("list_feedback", None)
        self._fb = d
        items = [i for i in d["items"] if self._filter == "all" or i["status"] == self._filter]
        self.feedback_panel.items = items
        self.no_feedback.visible = not items
        labels = {"new": "New", "read": "Read", "done": "Done", "all": "All"}
        for key, el in (("new", self.f_new), ("read", self.f_read), ("done", self.f_done), ("all", self.f_all)):
            n = len(d["items"]) if key == "all" else d["counts"].get(key, 0)
            el.text = "%s (%d)" % (labels[key], n)
            el.role = ["seg", "on"] if key == self._filter else ["seg"]

    def _set_filter(self, value):
        self._filter = value
        self._feedback()

    @handle("f_new", "click")
    def f_new_click(self, **event_args):
        self._set_filter("new")

    @handle("f_read", "click")
    def f_read_click(self, **event_args):
        self._set_filter("read")

    @handle("f_done", "click")
    def f_done_click(self, **event_args):
        self._set_filter("done")

    @handle("f_all", "click")
    def f_all_click(self, **event_args):
        self._set_filter("all")

    def _feedback_changed(self, **event_args):
        self._feedback()

    # ---- users
    def _users(self, query=None):
        d = state.call("list_users", query or None)
        self.users_panel.items = d["users"]
        self.users_count.text = state.plural(d["total"], "person", "people")

    @handle("search_box", "pressed_enter")
    def search_box_pressed_enter(self, **event_args):
        self._users(self.search_box.text)

    @handle("search_button", "click")
    def search_button_click(self, **event_args):
        self._users(self.search_box.text)

    # ---- the phrase library
    def _content(self):
        d = state.call("admin_content")
        self.c_access.text = " · ".join("%s %s" % (v, k) for k, v in sorted(d["by_access"].items())) or "No phrases yet"
        names = {"1": "Water cooler", "2": "Presentation", "3": "Board room"}
        self.c_units.text = "By unit: " + ", ".join("%s %s" % (names.get(k, "unit " + k), v) for k, v in sorted(d["by_unit"].items()))
        self.c_voices.text = "Recorded voices: %d French, %d English (the browser's voice reads the rest)" % (d["voices_fr"], d["voices_en"])
        self.c_interest_count.text = "%d requests in total (latest 40 below)" % d["interest_total"]
        self.c_interest.text = "\n".join("%s · %s · %s" % (state.short_date(i["when"]), i["who"], i["what"]) for i in d["interest"]) or "Nobody yet."
        lines = []
        for x in d.get("languages") or []:
            if not x["ready"]:
                lines.append("%s: the table isn't there yet. Open the app in the Anvil editor and accept the Schema "
                             "Mismatch alert (\"The schema of the source code is correct\")." % x["name"])
                continue
            todo = " (%d French phrases still to translate)" % x["missing"] if x["missing"] and x["code"] != "fr" else ""
            lines.append("%s: %s%s · %s" % (x["name"], state.plural(x["phrases"], "phrase"), todo,
                                            state.plural(x["voices"], "recorded voice")))
        self.c_langs.text = "\n".join(lines)
        x = d.get("extras") or {}
        self.c_extras.text = ("Uploaded so far: %s, %s (%d of them paid)." % (
            state.plural(x["reply"], "answer set"), state.plural(x["quebec"], "Québec phrase"), x["paid"]) if x.get("ready") else
            "The table phrase_extras isn't there yet: accept the Schema Mismatch alert in the Anvil editor first.")

    @handle("download_button", "click")
    def download_button_click(self, **event_args):
        anvil.media.download(anvil.server.call("admin_phrases_csv"))

    @handle("upload_loader", "change")
    def upload_loader_change(self, file, **event_args):
        """A CSV file with Spanish / Italian rows (see the help text on the Phrases tab and server PhraseFiles.py)."""
        if file is None:
            return
        r = anvil.server.call("admin_upload_phrases", file)
        self.upload_loader.clear()
        self.upload_result.visible = True
        if not r.get("ok"):
            self.upload_result.text = "Nothing saved. " + "\n".join(r.get("problems") or [r.get("error") or "That didn't work."])
            state.toast(r.get("error") or "That didn't work.", "error")
            return
        if r.get("extras"):
            self.upload_result.text = "Saved: %d added, %d updated.%s" % (
                r["added"], r["updated"], ("\nNot saved:\n" + "\n".join(r["problems"])) if r["problems"] else "")
            state.toast("Sets saved: %d added, %d updated" % (r["added"], r["updated"]), "ok")
            pocket.reset()
            self._content()
            return
        done = ", ".join("%d %s" % (n, {"es": "Spanish", "it": "Italian"}.get(c, c)) for c, n in sorted(r["by_lang"].items()))
        text = "Saved: %d added, %d updated (%s). %d French / English rows skipped." % (
            r["added"], r["updated"], done or "none", r["skipped"])
        if r["problems"]:
            text += "\nNot saved:\n" + "\n".join(r["problems"])
        self.upload_result.text = text
        state.toast("Phrases saved: %d added, %d updated" % (r["added"], r["updated"]), "ok")
        phrases.reset()
        self._content()
