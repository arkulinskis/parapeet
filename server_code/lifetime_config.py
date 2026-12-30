"""What lifetime access means in THIS app (Lifetime.py is the same in every app; this file is the app's own).

    APP_NAME   shown on the offer and on the Stripe receipt
    FREE       what everyone gets (shown on the offer, so people see what they keep)
    PAID       what the one-time price unlocks (shown on the offer); keep each line short
    PRICE      the one-time price in US dollars
    CAPS       fair-use limits for lifetime buyers per month, e.g. {"scans": 20} (check with Lifetime.within_cap)
    FREE_CAPS  the same limits for free users, e.g. {"scans": 3}
Written by tools/lifetime_rollout.py from APP_MAKER/money/lifetime/plan.json; edit freely afterwards.
"""
APP_NAME = "Parapeet"
FREE = [
    "Every phrase, mood, lesson and game you use today, in French, Spanish and Italian",
    "The pocket pack: 48 travel phrases with sound, saved on your phone",
    "30 answer sets in each language and 15 Québec phrases",
    "Trip countdown, Show it big, postcards, bingo and every health phrase",
]
PAID = [
    "39 recordings: the course read aloud, 2 hours",
    "The large Québec pack: 30 more expressions, each with when to use it",
    "12 more answer sets in each language, for phrasebook lines",
    "The full offline pack: every phrase your account opens, with its recorded voices, on your phone",
]
PRICE = 19
CAPS = {}
FREE_CAPS = {}
