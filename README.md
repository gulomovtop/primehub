# PrimeHub

A Telegram **catalog** bot for digital subscriptions (Gemini Pro, Spotify, etc.). Users browse
subscriptions; buying opens a chat with the shop admin. Everything after that — payment, delivery,
support — is handled manually by a human. There is no database, no payments, and no admin panel:
this is intentionally a small MVP, and that's a feature, not a gap. The only persistent state is a
single `users.json` file recording who has verified their phone number — no SQL, no ORM.

This document assumes no prior setup. Follow it top to bottom and you'll go from "nothing exists"
to "bot running on Railway."

---

## What you'll end up with

- A Telegram bot that: verifies a user's phone number **once, ever** → requires them to join your
  channel(s) (re-checked live every `/start`, since a user can leave later) → shows a catalog →
  sends buyers to your admin's DM to complete the sale manually.
- Every newly verified user (ID, username, name, phone, timestamp) posted to a private log channel
  only you can see — exactly once per user, never again on subsequent `/start`s.
- No server to maintain beyond the bot process and one small JSON file (no database, no web server).

---

## Prerequisites

- A Telegram account.
- Python 3.11+ if you want to run it without Docker, or Docker if you want to run it in a
  container (recommended — matches production).
- A [Railway](https://railway.app) account, if you're deploying (optional for local testing).

---

## Step 1 — Create the bot with BotFather

1. Open a chat with [@BotFather](https://t.me/BotFather) in Telegram.
2. Send `/newbot`.
3. Give it a display name (e.g. `PrimeHub`) and a unique username ending in `bot` (e.g.
   `primehub_shop_bot`).
4. BotFather replies with an **API token** that looks like `123456789:AAExxxxxxxxxxxxxxxxxxxxxxx`.
   Copy it — this is your `BOT_TOKEN`. Treat it like a password; anyone with it controls your bot.

---

## Step 2 — Create the private admin log channel

This is a channel only you (the shop owner) see. Every time a user verifies their phone number,
their details get posted here.

1. In Telegram, create a new **channel** (not a group) and make it **private**.
2. Add your bot as a member, then promote it to **administrator** (Channel → Administrators → Add
   Admin → search your bot's username). It needs admin rights to post messages.
3. Get the channel's numeric `chat_id`:
   - Easiest way: forward any message from the channel to [@userinfobot](https://t.me/userinfobot)
     — it will show you the channel's ID.
   - Alternative: temporarily add the channel as a mandatory channel, send a message in it, then
     call `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates` in a browser and look for
     `"chat":{"id":-100...}` in the response.
   - The ID will look like `-1001234567890` — always negative, always starting with `-100` for
     channels.
4. Save this number — it's your `ADMIN_LOG_CHANNEL_ID`.

---

## Step 3 — Create the mandatory channel(s)

These are the public channels users must join before they can use the bot (e.g. your announcement
channel).

1. Create one or more public Telegram channels, each with a public `@username`.
2. Add your bot as an **administrator** in each one — this is required, because the bot needs to
   call `getChatMember` to check whether a given user has joined, and that check fails silently if
   the bot isn't an admin.
3. Note down, for each channel:
   - `chat_id` (same method as Step 2 — forward a message to @userinfobot)
   - `username` (the part after `t.me/`, without the `@`)
   - a human-readable `title` (shown on the join button)

---

## Step 4 — Configure the bot's code

Open the project and edit these three files:

### `app/config/settings.py`

Replace the placeholder constants:

```python
BOT_NAME = "PrimeHub"                      # shown in bot messages
SHOP_ADMIN_USERNAME = "your_admin_username" # Telegram username the "🛒 Buy" button opens
SUPPORT_USERNAME = "your_support_username"  # Telegram username the "📞 Support" button opens
PROOFS_CHANNEL = "your_proofs_channel"      # Telegram username the "📢 Proofs" button opens
```

Each of these is just a Telegram `@username` — no `@` and no full URL, just the username.

### `app/config/channels.py`

Replace the sample entry with your real mandatory channel(s) from Step 3:

```python
MANDATORY_CHANNELS = [
    {"chat_id": -1001234567890, "username": "your_channel_username", "title": "Your Channel Name"},
    # add more dicts here for more than one mandatory channel
]
```

### `app/config/services.py`

Edit the `SERVICES` list to match your real catalog. Each entry needs exactly these four fields:

```python
{
    "id": "gemini_pro",          # short, lowercase, no colons — used internally, users don't see it
    "name": "🤖 Gemini Pro",      # shown in the list and detail view
    "price": "$8",                # a plain string, no currency math is done anywhere
    "description": "...",         # shown in the detail view, use \n for line breaks
},
```

Add, remove, or edit entries freely — there's no limit, and no pagination is implemented, so keep
the list to a reasonable length (a dozen or so reads fine as one screen).

---

## Step 5 — Set your secrets

Copy the example env file and fill in the two values from Steps 1 and 2:

```bash
cd /home/gulomov/primehub
cp .env.example .env
```

Edit `.env`:

```
BOT_TOKEN=123456789:AAExxxxxxxxxxxxxxxxxxxxxxx
DATABASE_URL=postgresql://user:password@localhost:5432/primehub
ADMIN_IDS=123456789,987654321
```

`DATABASE_URL` points at PostgreSQL (on Railway, add a Postgres service and reference its
`DATABASE_URL`). Tables are created automatically on startup via Alembic. `ADMIN_IDS` lists the
Telegram IDs allowed to use `/admin`. The old `ADMIN_LOG_CHANNEL_ID`, `DATA_DIR` and phone
verification no longer exist; any Railway Volume at `/data` is not needed.

Never commit `.env` to git — it's already covered by `.dockerignore` for the Docker image, but if
you put this in a git repo, add `.env` to `.gitignore` too. The same goes for whatever folder you
point `DATA_DIR` at locally — it holds real users' phone numbers.

---

## Step 6 — Run it locally and test

### Option A — Docker (recommended, matches production)

```bash
cd /home/gulomov/primehub
docker build -t primehub .
docker run --env-file .env primehub
```

### Option B — Without Docker

```bash
cd /home/gulomov/primehub
pip install -r requirements.txt
python -m app.main
```

### What you should see in the logs

On a healthy startup:

```
... INFO ... Loading verified-user store...
... INFO ... Starting PrimeHub health check...
... INFO ... Health check OK: channel @your_channel_username (chat_id=-100...) — bot is admin
... INFO ... Health check OK: admin log channel (chat_id=-100...) — bot is admin
... INFO ... Health check passed. Starting polling.
```

If `users.json` doesn't exist yet at `DATA_DIR`, you'll also see a one-time
`WARNING ... users.json not found ... starting from an empty store` line — that's expected on the
very first run and the file gets created immediately after.

If the bot isn't an admin somewhere, or a chat_id is wrong, you'll see an `ERROR` line naming the
exact chat, and the process will exit non-zero instead of starting in a broken state. Fix the
reason given, then re-run.

### Manually test the full user flow

Open a chat with your bot in Telegram and walk through:

1. Send `/start` → you get a "share phone number" prompt with a keyboard button.
2. Tap the button and share your contact → if you're a Telegram user with a non-Uzbek number,
   confirm it's rejected with a clear message and the button reappears. Test with a real +998
   number (or temporarily loosen the check in `utils.py` locally if you don't have one) to confirm
   acceptance.
3. Try forwarding someone else's contact card instead of using the button → confirm it's rejected.
4. After a valid number is accepted, check your **admin log channel** — a new message should
   appear with your ID, username, name, phone, and a UTC timestamp. Also check the file at
   `DATA_DIR/users.json` — your Telegram ID should now be a key in it.
5. You should now see the channel-join screen. Leave a mandatory channel (if you can) and tap
   **✅ I've Joined** → confirm you get an alert naming what's still missing. Join it, tap again →
   confirm you land on the main menu.
6. From the main menu: tap **🛍 Subscriptions** → tap any subscription → confirm details show →
   tap **🛒 Buy** → confirm it opens a chat with your `SHOP_ADMIN_USERNAME`. Tap **⬅ Back** twice
   to confirm you return to the list, then the main menu.
7. Tap **📞 Support** and **📢 Proofs** from the main menu → confirm they open the right chats/channels.
8. Send `/start` again → confirm you land straight on the main menu — **no contact button, and no
   new message in the admin log channel.** This is the behavior the phone step exists to guarantee:
   verification happens once, ever.
9. Leave a mandatory channel, then send `/start` again → confirm you're sent back to the join
   screen (not asked for your phone again), since channel membership is re-checked live every time
   but phone verification is permanent.
10. Restart the bot process (`Ctrl+C` and re-run, or `docker restart`) → send `/start` → confirm
    you still land on the main menu without re-verifying, as long as `DATA_DIR` points at the same
    folder both times.

---

## Step 7 — Deploy on Railway

1. Push this project to a GitHub repository (or connect Railway directly to a local repo if you
   set one up).
2. In Railway, create a new project from that repository.
3. **Important:** set the service type to **Worker**, not Web. This bot uses long polling and
   binds no HTTP port — a Web service will fail Railway's health checks and get killed.
4. **Attach a Volume**, mount path `/data` (Service → Settings → Volumes → New Volume). This is
   what makes phone verification survive a redeploy. Without it, the container's filesystem is
   wiped on every deploy, `users.json` disappears, and every user has to verify their phone again —
   which is exactly the bug this feature exists to prevent.
5. In the service's **Variables** tab, add:
   ```
   BOT_TOKEN=123456789:AAExxxxxxxxxxxxxxxxxxxxxxx
   ADMIN_LOG_CHANNEL_ID=-1001234567890
   DATA_DIR=/data
   ```
   `DATA_DIR=/data` must match the Volume's mount path from step 4.
6. Deploy. Railway will build the Dockerfile and start the container.
7. Check the deploy logs for the same health-check output described in Step 6. If it fails, the
   ERROR line tells you exactly which chat the bot needs to be re-added as admin to — fix it in
   Telegram and redeploy (no code change needed).

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Process exits immediately with `RuntimeError: Missing required environment variable` | `.env` not set, or Railway variables not saved | Check Step 5 / Step 7.5 |
| Health check fails for a channel | Bot isn't an admin there, or `chat_id` is wrong | Re-check Step 2/3 — the bot must be **administrator**, not just a member |
| `✅ I've Joined` always says a channel is missing even though you joined | You joined but the bot isn't an admin in that channel, so `getChatMember` can't see membership properly | Add the bot as admin (Step 3.2) |
| No message ever arrives in the log channel | Bot isn't an admin in the log channel, or `ADMIN_LOG_CHANNEL_ID` is wrong | Re-check Step 2; the failure is caught and logged, not thrown — check your process logs for `Failed to log verified user_id=...` |
| Everyone has to re-verify their phone after a redeploy | No Volume attached on Railway (or `DATA_DIR` changed between deploys), so `users.json` was wiped | Re-check Step 7.4 — the Volume's mount path must match `DATA_DIR` exactly |
| `/start` shows the phone step again even though this user verified before | Same as above — `users.json` doesn't have that user anymore, or `DATA_DIR` points somewhere new | Check the file at `DATA_DIR/users.json` for that user's Telegram ID |
| Log shows `users.json ... is invalid — starting from an empty store` | The file got corrupted (e.g. the process died mid-write on an unusual filesystem) | Not fatal — the bot starts with an empty store and rebuilds the file as users verify again. Only a concern if it keeps happening on every restart |

---

## Project structure reference

```
app/
  main.py              entrypoint: loads the user store, runs the startup health check, then polls
  storage.py           tiny JSON-file store of verified user IDs (users.json under DATA_DIR)
  config/
    settings.py        secrets (env vars) + static constants — edit this
    services.py        your subscription catalog — edit this
    channels.py        mandatory channels users must join — edit this
  handlers/
    start.py           /start, one-time phone verification, live channel verification
    menu.py            main menu
    catalog.py         subscription list, details, buy
  keyboards.py         every inline/reply keyboard
  texts.py             every user-facing string
  utils.py             phone validation, membership check, safe message editing
```

If you only ever need to change *content* (catalog, channels, usernames), you'll only touch the
three files in `app/config/`. Everything else is behavior and shouldn't need edits for normal use.
