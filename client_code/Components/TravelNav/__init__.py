from anvil import *
import anvil.js

from ._anvil_designer import TravelNavTemplate


class TravelNav(TravelNavTemplate):
    """The row of links on the travel pages; `page` is the one that's open."""

    def __init__(self, **properties):
        self._page = ""
        super().__init__(**properties)

    @property
    def page(self):
        return self._page

    @page.setter
    def page(self, value):
        self._page = value or ""
        for name, el in (("trip", self.l_trip), ("pocket", self.l_pocket), ("replies", self.l_replies),
                         ("sounds", self.l_sounds), ("quebec", self.l_quebec), ("bingo", self.l_bingo)):
            el.classes["on"] = name == self._page
            node = anvil.js.get_dom_node(el)
            if name == self._page:
                node.setAttribute("aria-current", "page")
            else:
                node.removeAttribute("aria-current")
