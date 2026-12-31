<p align="right"><a href="README.md">🇹🇷 Türkçe</a> · <b>🇬🇧 English</b></p>

<p align="center">
  <img src="docs/kapak.jpg" alt="Night palace" width="100%">
</p>

<h1 align="center">Telegram Giveaway Bot</h1>

<p align="center"><i>Entry and draw, all through DM buttons.</i></p>

<p align="center">
  <img alt="" src="https://img.shields.io/badge/Python%203-no%20dependencies-c9a24a?style=flat-square">
  <a href="https://t.me/cekilisbotu"><img alt="Telegram Channel" src="https://img.shields.io/badge/Telegram-Kanal%C4%B1-26A5E4?logo=telegram&logoColor=white&style=flat-square"></a>
  <img alt="" src="https://img.shields.io/badge/TR%20%2F%20EN-2b2620?style=flat-square">
</p>

<p align="center"><img src="docs/ayrac.svg" alt="" width="360"></p>

A Telegram giveaway bot written in Python 3 with **no external dependencies**. Simple setup: add your token, set your owner ID, run it.

> Only source code is published here: no token, personal data or server settings.

## Features

- `/start` is all you need; everything else is done with buttons in DM.
- 🇹🇷 Turkish / 🇬🇧 English language selector at the top; preference is saved per user.
- Publish one giveaway to multiple groups/channels with a shared participant pool.
- Entry question, primary option and tiered draw.
- **🚪 Late joiners:** the wizard asks "Should late joiners be able to enter?". With `Yes`, people who join the group after the giveaway started count as normal participants; with `No` they are kept in a separate list and evaluated last in the draw (just before previous winners). The count is only shown on the organizer's screens.
- Verse / hadith / quote selection (paginated list) and a suggestion menu; the verse line accepts no free text, only choices from the bot's built-in list.
- Winners are shown as clickable profile tags (`tg://user`) in the finished giveaway message.
- **Edit an active giveaway from DM:** end time, winners, participation target, verse and sponsor.
- **➕ Add a group later:** an active giveaway can be extended to another group/channel from DM (`📋 My Giveaways → giveaway → ➕ Add Group`); the participant pool and end time stay the same.
- **🗑 Cleanup after cancellation:** when a giveaway is cancelled, a `🗑 Delete this giveaway's messages` button appears in DM and removes the bot's panel, result and winner announcement messages from the groups.
- **🔔 Giveaway notifications:** turn on/off from DM; subscribers get a DM each time a new giveaway starts.
- **📅 New Year period closure:** new giveaways cannot be started every year from 24 December through 19 January inclusive (Türkiye time); existing giveaways keep running normally (entries, approvals, shipping). During the closure a button links to the Diyanet statement with a backup statement link.
- **📩 Result DM:** when a giveaway ends, the organizer gets a DM panel to approve the winner or close it with "✅ Complete Giveaway" (the group result message buttons keep working too).
- **📣 Channel announcements:** the bot posts a **short, concise** announcement to the channel only for **new feature** releases (no automatic posts for bug fix, maintenance or general releases); each version uses its own cover image (`assets/duyuru/v<version>.jpg`) and the release notes are reached through the inline link in the message (no separate button). The bot owner can use `🔧 Bot Management → 📣 Resend announcement (delete+send)` to remove the previous post and publish it again with an up-to-date image.
- **📦 Shipping info collection (optional):** when the giveaway ends the bot asks the organizer via DM "Should I collect the winner's shipping info?"; if "Yes", it collects full name, address and phone from the approved winner via DM (details arrive copyable). Once received, the organizer sends a screenshot of the data entered on the cargo site (`📋 My Giveaways` → giveaway → `📷` button, available at any time); the bot shows it back to the organizer as a **preview** and waits for approval, then delivers it to the winner. The winner replies "problem / no problem" and the screenshot round repeats if needed. If the winner does not reply, the organizer can skip with `⏭ Don't wait for approval` and move on to shipping; the winner can still reply until the cargo is marked as shipped. Shipping steps (`📦 Preparing`, `🚚 Shipped`) are always reachable from the giveaway detail screen via `📦 … · cargo actions`. If DM is closed it guides the winner from the group. Organizer manages "Preparing / Shipped / Remind" from DM. After the tracking info is sent to the winner, the bot replies to the giveaway message in the **group the winner joined from**, sharing the carrier name and a "has been shipped" note (the join group is stored per winner; if it differs from the main group the panel shows a `📍 Joined from` line). In the giveaway detail screen the winner's `🚚 Shipped` label is an embedded link to the tracking page (clickable, link preview disabled). Shipping delivery (`📦 Mark as delivered` or replying to the proof message in the group with `/kargoteslim`) is recorded only with a message link proving the delivery. When `/kargoteslim` is sent in the group, the bot saves the proof and its link, then asks the giveaway owner via DM **which giveaway** it belongs to (the giveaway related to the proof message is shown at the top with `📌`); after choosing, a confirmation panel appears, and if shipping tracking info has not been sent it warns `⚠️ You did not send the shipping tracking information. Do you still confirm the delivery?` with a `⚠️ Yes, Deliver Anyway` button. On confirmation a ✅ reaction is added to the proof and command messages and a "Delivery recorded" reply is posted; this reply stays permanently in the group (it is not deleted) so other members can see it. The "list sent to your DM" redirect for choosing the giveaway is deleted after 20 seconds. If `/kargoteslim` is used again for a message/giveaway whose delivery is already recorded, the bot does not open the selection; it sends the info to the command user via DM and posts a short redirect in the group that is deleted after 30 seconds. If the winner shares the delivery photo in the group as a reply to the giveaway's bot message, that giveaway is highlighted at the top of the owner's `📋 My Giveaways` list. The proof link is shown as `🔗 Shipping delivery proof` in the summary DM and in the archived giveaway detail screen. Once the main winner is approved, delivery and completion can proceed even if a reserve winner is still pending. When a giveaway is cancelled, its shipping records are cancelled too; the winner is no longer asked for shipping details and gets no reminders, and old shipping links/buttons stop working. In the giveaway detail screen, each winner awaiting shipping info has a `🔔 … · Hatırlat` button with the last reminder time/result (`✅ Başarılı` / `⚠️ Başarısız`) shown above it. The `📦 Mark as delivered` button appears only after the shipping info has been sent to the winner; the `/kargoteslim` command in the group works regardless. Shipping message IDs are stored when the messages are sent; the `✏️ … · update shipping message` button in the `Shipping Actions` panel lets you re-edit the winner message and the owner summary in the current format.
- **🏷️ Barcode / address confirmation:** before shipping, the organizer previews the barcode/label image and sends it to the winner; the winner approves the address in one tap or reports a wrong address with a new address, note and photo. The tracking link is optional in this step; if provided, it is suggested at the 🚚 Shipped step.
- **🗂️ Categorized giveaway details:** the long button list on the `📋 Giveaway details` screen is split into two categories: `📦 Shipping Actions` (delivery, winner shipping actions, barcode and reminders) and `🎁 Giveaway Actions` (winner approval, completion, redraw, editing, adding a group, ending, cancelling, open group). Sub-panels return to the detail screen via `⬅️ Back`.
— **⏰ Unfinished giveaway reminder:** if a giveaway's results are announced but it is still not completed (winner approval / shipping / archive pending), the organizer gets one DM reminder per day at the hour they started the giveaway; the `📋 Details` button opens approval, shipping, redraw and cancellation actions. If a shipping tracking link was sent to the winner within the last 24 hours, that day's reminder is skipped and resumes the next day at the same hour.
- **🏷 Real stage labels:** giveaway lists and the detail screen show each giveaway's stage: `⏳ Pending Approval` (main winner not approved; reserve winners do not block), `📦 Package being prepared` (approved, no tracking info yet), `🚚 Awaiting delivery` (tracking sent), `✅ Finished`, `📦 Delivered`.
- **🏆 Personal winners list:** approved winners are saved with their @username and a link to the giveaway they won; when adding one manually the link is optional, and non-Telegram links require confirmation. The link stays clickable but Telegram's automatic **link preview is disabled** (`link_preview_options.is_disabled`).
- Winner approval, redraw, cancellation, delivery tracking, permissions and maintenance mode.

## Screenshot

![Telegram DM interface preview](assets/arayuz-onizleme.jpg)

## Setup

1. Create your bot with [@BotFather](https://t.me/BotFather) and get the token.
2. Put the token in `bot_token.txt` or set the `TELEGRAM_BOT_TOKEN` environment variable.
3. Add your Telegram ID to `sahipler.json`:
   ```json
   {"idler": ["123456789"]}
   ```
4. Run:
   ```bash
   python3 cekilis.py
   ```

Add the bot to your group; make it admin if you use a channel. Data files are created automatically.

Details and version history: [CHANGELOG.md](CHANGELOG.md) · [Web page](index.html)

<p align="center"><img src="docs/ayrac.svg" alt="" width="360"></p>

<p align="center">
  <b>balyiyen</b> · <a href="https://t.me/yeb_dbm">Telegram</a> · <a href="https://github.com/balyiyen?tab=repositories">More tools</a>
</p>

<p align="center"><sub>Built with vibecoding.</sub></p>

<p align="center"><sub>Cover photo: Topkapı Palace Harem — <a href="https://commons.wikimedia.org/wiki/File:Topkapi_Palace_Harem_Interior_Rococo_Room.jpg">Emirrnk1</a>, <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a></sub></p>
