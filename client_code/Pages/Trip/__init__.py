from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import TripTemplate
from ... import langs, phrases, plan, pocket, pp, state, trip
from ... import pocket_data as D


class Trip(TripTemplate):
    """#trip: the trip countdown. A date, a language and the places -> five phrases a day (plan.py), then the same ones
    again as review once each had its day. Kept in this browser and, for members, in the account. The calendar file is
    the only reminder: the app sends nothing to anyone."""

    def __init__(self, args: tuple = (), **properties):
        super().__init__(**properties)
        self.recording_bar.page = "phrases:" + state.lang()
        self.lang, self.places, self.playing = state.lang(), [], False
        self.lang_panel.add_event_handler("x-chip", self._lang)
        self.place_panel.add_event_handler("x-chip", self._place)
        self.rows_panel.add_event_handler("x-known", self._known)
        self._draw()

    def _draw(self):
        t = trip.get()["trip"]
        self.setup_part.visible = not t
        self.count_part.visible = self.today_part.visible = bool(t)
        self.cancel_button.visible = False
        if not t:
            self._setup(None)
            return
        today = trip.today()
        left, d = plan.days_left(t, today), plan.for_day(t, today)
        name = langs.name(t["lang"])
        self.count_num.text = str(max(0, left)) if left >= 0 else "Enjoy"
        self.count_text.text = ("days to go" if left > 1 else "day to go" if left == 1 else "You leave today!" if left == 0 else "your trip")
        self.count_sub.text = "%s · %s · %s" % (name, state.short_date(t["date"]), ", ".join(D.place_name(p) for p in t["places"]))
        total = max(1, (plan.day_no(t["date"]) or 0) - (plan.day_no(t["start"]) or 0))
        strip = self.dom_nodes["strip"]
        strip.textContent = ""
        for n in range(min(total + 1, 31)):
            i = window.document.createElement("i")
            i.className = ("past" if n < d["day"] - 1 else "now" if n == d["day"] - 1 else "") + (" last" if n == min(total, 30) else "")
            strip.appendChild(i)
        self.dom_nodes["today_head"].textContent = "Today's five" if left >= 0 else "Five for today"
        self.today_sub.text = "Every phrase has had its day: now they come back, so they stay." if d["review"] else "Day %d. New ones first, then they come back." % d["day"]
        self._rows(t["lang"], d["ids"])
        nxt = plan.for_day(t, plan.date_of((plan.day_no(today) or 0) + 1))["ids"]
        self.tomorrow.text = "Tomorrow: " + " · ".join(p["en"] for p in trip.phrases_of(nxt))
        self.tomorrow.visible = left > 0
        self.calendar_button.visible = left >= 0
        self.saved_note.text = "" if state.me() else "Kept in this browser. With a free account it follows you to your phone."
        self.saved_note.visible = not state.me()

    def _rows(self, lang, ids):
        known = trip.known(lang)
        self.items_ = [pocket.from_travel(p, lang) for p in trip.phrases_of(ids)]
        self.rows_panel.items = [{"it": it, "answers": bool(pocket.replies(it["ref"], lang)), "known": it["ref"] in known} for it in self.items_]

    def _known(self, tid=None, on=False, **event_args):
        t = trip.get()["trip"]
        if not trip.set_known(t["lang"], tid, on):
            state.toast("Kept in this browser. It joins your account when the connection is back.")
        if on:
            pp.sfx("seed")

    # ---- the form
    def _setup(self, t):
        node = self.dom_nodes["date"]
        node.min = trip.today()
        node.value = t["date"] if t else plan.date_of((plan.day_no(trip.today()) or 0) + 14)
        self.lang = t["lang"] if t else state.lang()
        self.places = list(t["places"]) if t else ["meet", "cafe", "transit"]
        self._chips()

    def _chips(self):
        self.lang_panel.items = [{"text": langs.name(c), "value": c, "kind": "who", "on": c == self.lang} for c in langs.CODES]
        self.place_panel.items = [{"text": label, "value": k, "kind": "who", "icon": ic, "on": k in self.places} for k, label, ic in D.PLACES if k != "health"]

    def _lang(self, value=None, **event_args):
        self.lang = value
        self._chips()

    def _place(self, value=None, **event_args):
        if value in self.places:
            self.places.remove(value)
        else:
            self.places.append(value)
        self._chips()

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        date = str(self.dom_nodes["date"].value or "")
        n = plan.day_no(date)
        if n is None or n < (plan.day_no(trip.today()) or 0):
            state.toast("Pick a date from today on.", "error")
            return
        if not self.places:
            state.toast("Pick at least one place.", "error")
            return
        old = trip.get()["trip"]
        kept = trip.set_trip(date, self.lang, self.places)
        if old and old["lang"] == self.lang and old["places"] == [k for k, _, _ in D.PLACES if k in self.places]:
            trip.get()["trip"]["start"] = old["start"]  # only the date moved: the days go on where they were
            kept = trip.set_known(self.lang, "", False)
        if self.lang != state.lang():
            phrases.switch(self.lang)
            if self.layout is not None:
                self.layout.show_lang()
        state.toast("Countdown started." if kept else "Saved in this browser. It joins your account when the connection is back.", "ok")
        self._draw()

    @handle("change_button", "click")
    def change_button_click(self, **event_args):
        self._setup(trip.get()["trip"])
        self.setup_part.visible, self.cancel_button.visible = True, True
        self.count_part.visible = self.today_part.visible = False

    @handle("cancel_button", "click")
    def cancel_button_click(self, **event_args):
        self._draw()

    @handle("end_button", "click")
    def end_button_click(self, **event_args):
        if confirm("The countdown goes. The phrases you know and your bingo ticks stay.", title="Remove this trip?",
                   buttons=[("Keep it", False), ("Remove it", True)], role="app-dialog"):
            trip.end_trip()
            self._draw()

    @handle("calendar_button", "click")
    def calendar_button_click(self, **event_args):
        pp.PP.saveText("parapeet-trip.ics", "text/calendar", trip.ics())
        state.toast("Open the file to add the days to your calendar. Nothing is sent to anyone.", "ok")

    # ---- all five in a row
    @handle("play_button", "click")
    def play_button_click(self, **event_args):
        if self.playing:
            self._stop()
            return
        self.playing = True
        self.play_button.text, self.play_button.role = "Stop", ["btn", "ic-stop"]
        self._play(0)

    def _play(self, n):
        if not self.playing or n >= len(self.items_):
            self._stop()
            return
        pocket.speak(self.items_[n], lambda result, how: window.setTimeout(anvil.js.report_exceptions(lambda *a: self._play(n + 1)), 700))

    def _stop(self):
        self.playing = False
        pp.stop()
        self.play_button.text, self.play_button.role = "Play all five", ["btn", "ic-play"]

    @handle("", "hide")
    def form_hide(self, **event_args):
        self.playing = False
        pp.stop()
