"""The app starts here (anvil.yaml: startup module). One server call to learn who is signed in (Anvil's loading
spinner shows meanwhile), the Privacy & Terms kit, then the page for the address in the browser bar."""
import anvil.server

from . import game, legal, router, state
from . import session_guard

session_guard.start()  # an expired server session reloads quietly instead of "Session expired, refresh now"

LEGAL_THEME = {"accent": "#2e9e4f"}  # colours for the Privacy & Terms page (match --c-brand in app.css)

legal.setup(LEGAL_THEME)
try:
    state.set_me(anvil.server.call("get_me"))
except Exception as _e:  # no network: the pocket pack and the other travel pages still open (router.OFFLINE)
    if type(_e).__name__ not in ("AppOfflineError", "TimeoutError"):
        raise
    state.set_offline(True)
if state.me():
    legal.refresh_soon()
    game.merge_guest()  # anything learned as a guest in this browser joins the account
from . import lifetime  # one-time unlock: free until the App Secret stripe_secret_key is set
if not state.offline():
    lifetime.handle_return()
router.start()
