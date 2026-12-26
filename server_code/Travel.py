"""Members' trip, known travel phrases and bingo ticks: one `travel_notes` row each (rules: client_code/plan.py).
Only the owner reads or changes it; nothing here is ever sent to anyone. While the table doesn't exist yet (Schema
Mismatch not accepted) the functions answer {"ok": False} and the browser keeps its own copy."""
import anvil.server
from anvil.tables import app_tables

from . import common as C
from . import plan


def table():
    try:
        return app_tables.travel_notes
    except AttributeError:
        return None


@anvil.server.callable(require_user=True)
def sync_travel(local):
    """Joins this browser's copy with the account's, saves and returns the result."""
    user = C.require_user()
    t = table()
    if t is None:
        return C.fail("Saved in this browser only for now.")
    row = t.get(user=user)
    data = plan.join(row["data"] if row is not None else {}, local)
    if row is None:
        t.add_row(user=user, data=data, updated=C.now())
    elif data != row["data"]:
        row.update(data=data, updated=C.now())
    return C.ok(travel=data)


@anvil.server.callable(require_user=True)
def save_travel(local):
    """This browser's copy as it is now (a phrase or a square can be unticked, so no joining here)."""
    user = C.require_user()
    t = table()
    if t is None:
        return C.fail("Saved in this browser only for now.")
    data = plan.clean(local)
    row = t.get(user=user)
    if row is None:
        t.add_row(user=user, data=data, updated=C.now())
    else:
        row.update(data=data, updated=C.now())
    return C.ok()


def forget(user):
    """Account deletion."""
    t = table()
    if t is not None:
        for row in t.search(user=user):
            row.delete()
