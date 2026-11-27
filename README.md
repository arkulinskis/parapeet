# Parapeet

French, Spanish and Italian phrases in ten moods. Each phrase comes in ten versions, one per situation: neutral, to a colleague, a client,
your boss, someone angry ("Hothead"), a tense moment ("Frustrated"), someone sad ("Comfort"), your partner ("Lover"),
someone you admire ("Admiring") and just for a laugh ("Silly"). Learners swipe through the moods, play short
Duolingo-style lessons, earn seeds and keep a streak, all to catch Parapeet, the parakeet who stole their words.
For people who already know some of the language and want to sound natural, polite or warm. Built on [Anvil](https://anvil.works)
as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels).

- **App repo:** github.com/arkulinskis/parapeet, branch `master` (the native-Forms rebuild was merged on 2026-11-02;
  the original 2023-2025 app is in the history before that).
- **Live:** https://parapeet.com. An Android app (Play Store, TWA `com.parapeet.twa`) wraps the site.

## Languages

French, Spanish and Italian (`client_code/langs.py`). A flag button in the header (and three tabs on the landing page)
switches the language; the browser remembers it. Every phrase keeps its LineID in every language, so the English in
FrenchSentences_translation serves all three. Texts: FrenchSentences, SpanishSentences, ItalianSentences (same
columns); voices: VoiceFiles, VoiceFiles_spanish, VoiceFiles_italian (the browser's voice reads the rest, in the right
language). Seeds, streak, daily goal and badges are shared; each language keeps its own "Got it" / mastery, lesson
stars and saved phrases. The formal / familiar badge follows the language: vous / tu, usted / tú (also -le / -te
endings: ayudarle, verte), Lei / tu (formal Lei is written with a capital: aiutarLa, la Sua). The speech check listens
in fr-CA, es-ES or it-IT.

The 13 sample phrases come translated (server_code/sample_phrases.py). On the live app they fill the empty Spanish and
Italian tables by themselves, but only where the French in the database is word for word the sample's French. The rest
of the library is translated as a file: **Admin → Phrases → Download all phrases (CSV)** gives one row per phrase per
language (Lang, LineID, CategoryID, Availability, Basic ... Stupid); add `es` / `it` rows and **Upload Spanish / Italian
(CSV)**. Only Spanish and Italian rows are written (same LineID = update, empty cells keep the old text; a new LineID is
added); French and English rows are skipped. Excel's `;` files and Windows encoding are understood.

## What it does

**Phrasebook (`#practice`, anyone)**
- A swipe card: drag sideways for the next or previous mood, up for the next phrase, down to go back, tap to flip to the
  English. The card follows the finger, tilts, shows which mood is coming, and flies off.
- Colour-coded mood chips above the card and dots below it; the words a mood adds to the neutral sentence are
  highlighted; every card says whether it is formal or familiar ("vous" / "tu", "usted" / "tú", "Lei" / "tu").
- Computer: big mood arrows beside the card, Previous / Next phrase under it, and keys (arrows, Space flips, Enter
  listens). Phone: a thumb dock at the bottom (previous phrase, previous mood, next mood, Next phrase).
- Tools: Listen (recorded voice when the database has one, otherwise the browser's voice with a pace and pitch per
  mood), Say it (speech check, 3 seeds), Got it (1 seed), Save to my phrasebook, Record me + My voice (stays in the
  browser), All moods (the ten versions side by side, listen to each, jump to one), Hands-free lesson (rhythms such as
  English / pause / the phrase / pause, chosen moods, 5 to 30 minutes, keeps the screen awake, optional soft music from the
  app's Music table).
- A side panel explains the mood: who you're talking to, how it sounds, what to listen for, the neutral version.
- Every card has its own address (`#practice/<LineID>/<mood>`), so a phrase can be shared.

**Play (`#play`, anyone)**: the trail. The chase meter (stages from "Parapeet spotted" to "Caught him!" at 3,000 seeds),
streak, seeds, daily-goal ring, then each unit (Water cooler, Presentation, Board room) as a winding path of lessons of
five phrases, a mood challenge per unit, and locked lessons (Join free / Coming soon). "Weak spots" builds a review
from the cards the learner knows least or hasn't seen for a while. New players hear the story of Parapeet (with their name).

**Lessons (`#lesson/<key>`)**: about ten exercises: what does it mean, which mood is this, write it in French / Spanish / Italian with word
tiles, what did you hear, now say it to <someone> (pick the right mood version), say it out loud (speech check; "I can't
speak right now" turns speaking off for 30 minutes). Check / Continue bar, wrong answers come back once at the end,
keys 1-4 and Enter, sounds, the mascot reacts. End screen: seeds, right-first-time %, streak, stars, new badges, confetti.

**Phrase finder (`#find`, anyone)**: "What do you need to say, and to whom?" Type a few words (English or the
language being learned; "late", "thank you", "meeting") or tap a suggestion chip, then pick who's listening: every result
is shown in that mood with its English, the formal / familiar badge and a register tip ("Boss: formal vous. At work, keep
vous until they offer tu"). Listen, Save, All moods, Open card. Words like "boss" or "wife" pick the listener by
themselves. The address keeps the search (`#find/pen/boss`). Guests see how many member phrases also match; no match =
"Ask for this phrase" (members; it lands in Admin with the other requests). Links: landing hero box, phrasebook top bar,
the trail.

**Mood Duel (`#duel`, anyone)**: five "which mood is this?" cards, a score, then a challenge link (share sheet on
phones, copy elsewhere, WhatsApp). The friend opens `#duel/<lang>/<12-Boss.15-Lover...>/<name>/<score>` signed out,
sees "Anna got 4/5", plays the same cards with the same options, and gets both scores, confetti on a win and a review
with Listen. Show English helps friends who don't learn the language. Seeds count (no lesson stars).

**Practice call (`#call`, anyone)**: pick a caller (your boss, a client, a colleague, your partner, someone upset); the
phone rings; each of 5 turns gives only the English cue and listens for 8 seconds while you answer from memory. Then
the match %, the line in that mood's voice and "Say it once more with them" (shadowing). Without a mic (or "I can't
speak right now"): say it in your head, Reveal, "I got it / Not yet". End card: "Call ended · 4/5 · +N seeds".

**Progress (`#progress`, anyone)**: the chase, seeds, streak (and best), lessons, phrases said out loud, the daily goal
(Casual 10 / Regular 20 / Serious 40 / Intense 80, +10 bonus seeds when reached), the last 14 days, how well each mood
is known, and 15 badges (Diplomat, Peacemaker, Romantic, Class clown, Mood ring, streaks, seeds...).

**My phrasebook (`#saved`, members)**: saved and typed-in phrases with listen, edit, delete, and a quiz (see the meaning,
type the phrase; accents and capitals don't matter; weaker phrases come up more often). One phrasebook per language.

**Guests and accounts**: everything except My phrasebook works without an account; guests keep progress in the browser,
and it moves into the account on sign-up or sign-in. Guests see the free sample (Availability "basic"), members also
the "free" phrases, customer_type "premium" also "premium" ones. People who used the original app get their old likes
and "spoken" marks as seeds and mastery the first time they open the new one.

**Also**: landing page with language tabs and a live swipeable card, Privacy & Terms (legal kit), Submit feedback (Prepsto), profile
(name, sound effects, voice speed, speaking exercises, delete my account), admin (overview, older feedback, users,
the phrase library by unit/access/voices, the languages with what's still to translate, phrase CSV download and
Spanish / Italian upload, and the "more phrases" requests), light and dark, the Android asset links.

## Lifetime access ($34)

One payment unlocks the paid extra for good. **Off until the App Secret `stripe_secret_key` is set**: until then
everything is free and nothing about prices shows. Setup: `APP_MAKER/money/lifetime/STRIPE_SETUP.md`.

- **Free:** Every basic and free phrase in 10 moods (FR/ES/IT), Play, lessons, the Phrase finder, Mood Duel,
  Practice call, the phrasebook.
- **Paid:** **The premium phrase sets** (Availability "premium"): `Phrases.level_of` gives buyers the premium level
  once the gate is on (customer_type "premium" still works); a locked premium lesson on Play opens the offer
  (`Pages/Play` `_open_lesson`).
- Buy: Profile -> Lifetime access (shown once the key is set). Admin -> Lifetime sales ($34): capture, cancel,
  refund, give free, or switch the gate off. Code: `server_code/Lifetime.py`, `server_code/lifetime_config.py`, `client_code/lifetime.py`,
  `client_code/Dialogs/LifetimeOffer`, `client_code/Dialogs/LifetimeSales` (shared files from APP_MAKER/template-forms).

## Setting it up in Anvil (once)

The app already exists in Anvil (parapeet.com) and runs `master`. After a push that adds tables or columns:
1. Open the app in the Anvil editor.
2. Accept the **Schema Mismatch** alert with **"The schema of the source code is correct"**. The rebuild added the
   `progress` table, `app_settings`, `feedback` and new columns on `users` (display_name, is_admin, is_demo, last_seen,
   legal_*); Spanish and Italian added SpanishSentences, ItalianSentences, VoiceFiles_spanish, VoiceFiles_italian and
   UserNotes.Lang. No table or column is removed. Until it's accepted, French keeps working and the Spanish / Italian
   picker shows no phrases.
3. Check the **Users** service (email + password, Continue with Google, sign-up on).
4. Sign in with your admin email (App Secret `admin_emails`) once (that account becomes admin).

<!-- libraries:start -->
## Libraries and outside services

What this project uses besides its own code. Generated by `APP_MAKER/tools/libraries.py`; to change it, edit `APP_MAKER/libraries/catalog.py` and re-run the script.

| Name | How it gets in | Used here for |
|---|---|---|
| [YouTube embeds](https://developers.google.com/youtube/player_parameters) | Outside web service | Plays a YouTube video inside the page (the privacy-friendlier youtube-nocookie address). |
| [Google Fonts](https://fonts.google.com) | Loaded from a CDN | Fredoka, Nunito |

**Built into the browser:** Canvas 2D, Speech synthesis, Speech recognition, Web Audio API, Camera, microphone and screen, MediaRecorder, Screen Wake Lock, Vibration, localStorage, File downloads (Blob).

**Anvil platform:** Anvil, Anvil Data Tables, Anvil Email, Anvil JS bridge (anvil.js), Anvil Secrets, Anvil Users, Anvil Google service, Anvil HTTP, Anvil timezones (anvil.tz), Anvil Media.

**Build and test tools (not shipped):** Node.js, Headless Chrome (DevTools Protocol), PyYAML.

<!-- libraries:end -->

## Working on it

See `.claude/skills/parapeet/SKILL.md`. In short:

```
python tools/check.py                    # Anvil's validator, JS syntax, asset hashes, server tests -> ALL CHECKS PASSED
python -I tools/ui_test.py               # the real app in the Anvil App Server (Docker) driven by headless Chrome
python -I tools/ui_test.py --shots DIR   # + screenshots of every page (desktop/phone, light/dark, guest/member)
git push origin master                   # deploy (Anvil runs master)
```

## Project layout

```
client_code/    startup, router, state, auth, legal; langs (French / Spanish / Italian), tones (the ten moods), gamerules (seeds, streaks, badges: shared
                with the server), drills (lesson builder), phrases (library + voices), game (progress), pp (JS engines)
                Layouts/Shell; Pages/ Landing Play Practice Lesson Progress Saved Auth Profile Admin;
                Components/ PhraseCard Bird Ring; Items/*; Dialogs/ CompareMoods NoteEdit HandsFree Story Gestures LanguagePick
server_code/    Phrases, PhraseFiles (CSV download / upload), Progress, Notes, Admin, Accounts, Feedback, DemoData
                (+ sample_phrases: an empty database, and the first Spanish / Italian), ServerModule1 (the original functions + Android asset links + delete_account), common,
                SchemaCheck, legal_server
theme/assets/   app.css, icons.css (generated), app-kit.js, pp-card.js (swipe card), pp-audio.js (voice, speech,
                recorder, sounds, confetti), theme.css (spinner), icon.svg + PNGs, manifest.json, legal-kit.js
tools/          check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```
