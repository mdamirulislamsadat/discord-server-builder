"""Everything that makes up the meow & meow server: roles, channels, guides and bots.

Edit this file and re-run build.py to change the server.
In guide text:  {#key} -> link to that channel,  {@key} -> a role,  {e:name} -> one of our custom emojis.
"""

BOT_NAME = "Meow Butler"

GUARDIAN_PERMS = [  # a trusted co-admin: can keep the place tidy, can't ban or change the server itself
    "kick_members", "moderate_members", "manage_messages", "pin_messages", "manage_threads", "manage_nicknames",
    "manage_events", "create_events", "mute_members", "deafen_members", "move_members", "create_instant_invite",
    "mention_everyone", "view_audit_log", "manage_roles",
]

ROLES = [  # top to bottom; channel access comes from the channel settings below, not from these
    dict(key="orange", name="🍊 Orange Meow", color=0xF6A75B, hoist=True),
    dict(key="grey", name="☁️ Grey Meow", color=0xAAB6C6, hoist=True),
    dict(key="topcat", name="👑 Top Cat", color=0xFFD166),
    dict(key="guardian", name="🛡️ Guardian Cat", color=0x9B8CFF, perms=GUARDIAN_PERMS),
    dict(key="crew", name="🐾 Meow Crew", color=0xF7A8B8, hoist=True),
    dict(key="kitten", name="🐣 Kitten", color=0xFFE29A, hoist=True),
    dict(key="paper", name="📄 Paper Club", color=0xA0C4FF, mentionable=True),
    dict(key="game", name="🎮 Game Night", color=0xC3A6FF, mentionable=True),
    dict(key="ship", name="🚀 Ship Alerts", color=0x7FD1B9, mentionable=True),
    dict(key="bots", name="🤖 Robo-Kitties", color=0x6EC3E8, hoist=True),
]
OWNER_ROLES = ["orange", "topcat", "crew", "paper", "game", "ship"]
FRIEND_ROLES = ["grey", "guardian", "crew", "paper", "game", "ship"]

# For the owner handbook: who each role is for and what it means (powers are read live from Discord).
ROLE_HELP = {
    "orange": "You, the orange cat in the icon. Name color + own spot in the member list.",
    "grey": "Your friend, the grey cat. Name color + own spot in the member list.",
    "topcat": "The owner only. A crown badge; the owner already has every power.",
    "guardian": "A co-admin you fully trust (your friend). Keeps the place tidy; can't ban or change the server.",
    "crew": "You, your friend, project partners. Unlocks 🔒 The Lab, Library, Thinking Box and Window Perch, "
            "and posting in announcements.",
    "kitten": "Guests and casual friends. A label only: they see the public rooms.",
    "paper": "Ping role: @Paper Club calls everyone for a reading session.",
    "game": "Ping role: @Game Night gathers everyone for games.",
    "ship": "Ping role: @Ship Alerts announces launches.",
    "bots": "Given to bots automatically. Groups them in the member list.",
}

# Channels the Cat Courier posts into (GitHub Actions + webhooks, see cat-courier/).
COURIER_NAME = "Cat Courier"
COURIER_REPO = "https://github.com/mdamirulislamsadat/cat-courier"
COURIER_FORM = COURIER_REPO + "/actions/workflows/courier.yml"
FEED_HOW = ("This channel fills itself every hour, nothing to do.\n"
            f"🔎 **Papers on a topic?** Open [the Cat Courier form]({COURIER_FORM}) → **Run workflow** → "
            "*search papers* → type keywords → results land in {#radar}.\n"
            "🎯 **Watch a topic forever?** Same form → *follow keywords*.")

# "▶️ How to use it" on each channel's pinned guide.
HOW = {
    "welcome": "1. Read **The Cat Code** below\n2. Check {#roles} to see what your role unlocks\n"
               "3. Say hi in {#general} {e:meow_happy}",
    "roles": "Only the owner (and 🛡️ Guardian Cats) can give roles: right-click a person → **Roles** → tick the "
             "boxes. On a phone: tap their name → **Manage** → **Roles**.",
    "announce": "Type your news (only 🐾 Meow Crew can post here). Launching something? "
                "Add {@ship} to ping everyone who wants launch alerts.",
    "cheatsheet": "Find the bot below → go to its channel → type `/` and pick the bot to see every command "
                  "with a description.",
    "general": "Just type!\n• Long topic? Hover a message → **Create Thread**\n• GIF: `/giphy <word>`\n"
               "• Our stickers: 🙂 → **Stickers**",
    "memes": "Drag & drop images, or `/giphy <word>` and `/tenor <word>` for GIFs. "
             "Our cat stickers: 🙂 → **Stickers**.",
    "pics": "Drag & drop photos (or ➕ → **Upload a File**) and add a caption. Hide one: tick **Mark as spoiler**.",
    "finds": "Paste the link + one line on why it's cool. Want to discuss? Hover → **Create Thread**.",
    "v_couch": "Click the channel to join. 🎤 mute · 🎧 deafen · 🖥️ share screen · 🚀 Activities · 📞 leave.",
    "projects": "Click **New Post** → title → fill in 🎯 Goal / 🧩 Plan / 🔗 Links → pick a tag → **Post**.\n"
                "Update it by replying in the post; change its tag with ••• → **Edit Tags**.",
    "code": "Paste code between \\`\\`\\`py and \\`\\`\\` (swap `py` for your language). Screenshots: drag & drop. "
            "One bug = one 🧵 thread.",
    "todo": "One task per message: `[ ] task · @who · by when`. React 👀 when you start, ✅ when done, ❌ if dropped.",
    "stash": "Paste a link + what it is. Important? Right-click → **Pin Message**. "
             "Find it later with the 📌 icon (top right) or search `in:resource-stash`.",
    "v_cowork": "Join → 🖥️ **Share Your Screen** to pair-program. Music: type `m!play <song>` in {#music}.",
    "papers": "Click **New Post** → paper title + link → pick a tag (📥 To Read…) → **Post**. After reading, reply "
              "with the review template and switch the tag to ✅ Read.",
    "notes": "Start with the **paper name in bold**, then your note or quote. Find it later: search `in:reading-notes <word>`.",
    "v_reading": "Join and mute 🎤 while reading. Gather everyone by typing {@paper} in {#general}.",
    "brainstorm": "Type ideas, one per message. React 💡 on the good ones. Two 💡 = give it a post in {#projects}.",
    "wild": "Just type it. React 🌙 if it deserves a second look in daylight.",
    "decide": "Click **+** (left of the message box) → **Create Poll** → question + options → **Post**. "
              "Big decision? Hover → **Create Thread** for pros and cons.",
    "v_brainstorm": "Join → 🖥️ share a whiteboard (excalidraw.com is free, no login) → talk it out.",
    "labnews": FEED_HOW, "hotpapers": FEED_HOW, "arxiv": FEED_HOW, "acl": FEED_HOW, "blogs": FEED_HOW,
    "radar": f"Open [the Cat Courier form]({COURIER_FORM}) → **Run workflow** → choose:\n"
             "• *search papers* + keywords → the top papers land here in ~1 minute (already-posted ones are skipped)\n"
             "• *follow keywords* → every hour, new matching papers, lab posts, blogs and videos land here\n"
             "• *unfollow keywords* · *list my keywords*\n"
             "Separate keywords with commas. Optional: how many (5/10/20) and order (relevant / newest). "
             "Works in the GitHub phone app too.",
    "games": "Type `/` and pick **Dank Memer** to see every command. Start with `/daily` → `/fish` → `/blackjack`. "
             "Real games: join {#v_games} → 🚀.",
    "catch": "Owner, once: type `/setup` here. Then when a cat appears, be the first to type `cat`. "
             "Check `/inventory`, `/leaderboards`, `/achievements`, `/help`.",
    "ytfeed": f"Fills itself every hour. Add a YouTube channel: edit `feeds.json` in the [cat-courier repo]({COURIER_REPO}) "
              "(how-to in {#cheatsheet}). Watch one together: post it in {#watch}.",
    "watch": "Post the link. React 🍿 to vote. Showtime: join {#v_movie} → 🚀 → **Watch Together** → paste the links.",
    "music": "1. Join {#v_radio} (or Cozy Couch / Co-Working)\n2. Type `m!play <song or link>` here\n"
             "3. `m!pause` · `m!skip` · `m!leave` · `m!help` for everything",
    "botplay": "Invite a bot from its official site (untick **Administrator**), then use it here. Locking it to this "
               "room is explained in the owner handbook.",
    "v_games": "Join → click 🚀 **Activities** → pick a game. Gather everyone by typing {@game} in {#general}.",
    "v_movie": "Join → 🚀 → **Watch Together** → paste YouTube links from {#watch}.",
    "v_radio": "Join → type `m!play <song>` in {#music}.",
    "v_afk": "Nothing to do: idle 15 minutes in a call and you're moved here. Click another channel to wake up.",
}

EMOJI_FALLBACK = {
    "meow_happy": "😺", "meow_stars": "🤩", "meow_sleepy": "😴", "meow_nerd": "🤓", "meow_idea": "💡",
    "meow_cool": "😎", "meow_angry": "😾", "meow_cry": "😿", "meow_shock": "🙀", "meow_sus": "🤨",
    "meow_party": "🥳", "meow_blep": "😛", "paw": "🐾", "fish": "🐟", "yarn": "🧶",
}

# Third-party bots: which channels each one may see. Matched by bot user id or role name.
# A bot that genuinely needs more in its own rooms can get it with e.g. extra=dict(manage_webhooks=True).
BOTS = [
    dict(name="Cat Bot", ids=[966695034340663367], match=["cat bot"], channels=["catch"],
         invite="https://catbot.minkos.lol/invite",
         about="Cat-catching game: `/setup` once, then type `cat` when one spawns. `/inventory` · `/leaderboards` · "
               "`/achievements` · `/help`"),
    dict(name="Dank Memer", ids=[270904126974590976], match=["dank memer"], channels=["games"],
         invite="https://discord.com/oauth2/authorize?client_id=270904126974590976&scope=bot%20applications.commands&permissions=105495522496",
         about="Fake-coin economy & minigames: `/daily` · `/fish` · `/hunt` · `/dig` · `/blackjack` · `/highlow` · "
               "`/meme` · `/balance` · `/pets view`"),
    dict(name="Jockie Music", ids=[411916947773587456], match=["jockie"],
         channels=["music", "v_radio", "v_cowork", "v_couch"],
         invite="https://top.gg/bot/411916947773587456",
         about="Music in calls (Spotify, SoundCloud… links): `m!play` · `m!pause` · `m!skip` · `m!leave` · `m!help`"),
]
DEFAULT_BOT_CHANNELS = ["botplay"]  # where any other bot is allowed

AFK_CHANNEL = "v_afk"
SYSTEM_CHANNEL = "general"

FOOTER = "meow & meow  ·  🐾 pinned guide"

# Channel types: text, voice, forum.  readonly = only the house can post (bots in their own rooms still can).
CATEGORIES = [
    dict(name="👑 Top Cat's Den", color=0xFFD166, owner_only=True, channels=[
        dict(key="handbook", type="text", name="📕┃owner-handbook", readonly=True, handbook=True,
             topic="Owner only: the full manual of this server, kept up to date by the builder 📕"),
    ]),
    dict(name="🏠 The Front Porch", color=0xF6A75B, channels=[
        dict(key="welcome", type="text", name="😺┃welcome-mat", readonly=True,
             topic="Wipe your paws! Start here: welcome, house rules and a map of the house 🐾",
             posts=[
                 dict(title="🐾 Welcome home to meow & meow!", image="banner.png", pin=True, desc=(
                     "This is a tiny, cozy house for **two curious cats** who like to:\n\n"
                     "{e:meow_idea} build **projects** together\n"
                     "{e:meow_nerd} read (and roast) **research papers**\n"
                     "{e:meow_party} **brainstorm** wild ideas, the wilder the better\n"
                     "{e:meow_blep} and sometimes do absolutely nothing productive, as cats do\n\n"
                     "Every channel has a 📌 **pinned guide** that says what it's for. "
                     "Lost? Scroll down for the map, check {#roles} for who gets which role, "
                     "or {#cheatsheet} for every bot command.")),
                 dict(title="📜 The Cat Code (house rules)", thumb="paw", pin=True, desc=(
                     "**1. Snacks and credit are split 50/50.** Always. Even if one cat did 51%.\n"
                     "**2. No idea is a dumb idea.** Every idea gets a sniff before it gets judged.\n"
                     "**3. If it fits, it sits.** Not sure where something goes? Drop it in {#general}.\n"
                     "**4. Knock things off the table, not each other.** Roast the paper, never the cat.\n"
                     "**5. Naps are sacred.** Going quiet for a while? Drop a {e:meow_sleepy} so nobody worries.\n"
                     "**6. Celebrate every ship.** Finished something, even tiny? Shout it in {#announce}.\n"
                     "**7. Zoomies are allowed** in {#memes} and {#games} at any hour.")),
                 dict(title="🛡️ Guard Cat rules (staying un-hacked)", thumb="meow_angry", pin=True, desc=(
                     "Cats are curious. Hackers count on that. Hiss at these:\n\n"
                     "**🔑 Turn on 2FA.** User Settings → My Account → Enable Authenticator App. "
                     "Most stolen Discord accounts didn't have it.\n"
                     "**📷 Never scan a QR code** someone sends you \"to verify\" or \"to claim a gift\". "
                     "Scanning a Discord QR code logs *them* in as *you*.\n"
                     "**🎁 Free Nitro / Steam gift links are traps.** Real gifts show up as an embed card "
                     "with an **Accept** button, never a plain link to a weird site.\n"
                     "**💻 Never run files, scripts or \"game betas\"** a stranger (or a friend acting weird) sends you. "
                     "If a friend suddenly asks, call them to check it's really them.\n"
                     "**🤖 Adding a bot?** Only from its official site, check for the ✅ verified badge, and "
                     "**untick Administrator** on the permissions screen. New bots go to {#botplay}.\n"
                     "**🔗 Logging into a website with Discord?** The address bar must say `discord.com`. "
                     "Never type your password anywhere else.\n\n"
                     "Invite links can only be made by the server owner, so nobody sneaks in through a back door.")),
                 dict(title="🗺️ Map of the house", thumb="yarn",
                      desc="🔒 = only for {@crew} (see {#roles}). Guests see the rest.", fields=[
                     ("🏠 The Front Porch", "{#welcome} you are here · {#roles} who gets which role · "
                                           "{#announce} big news · {#cheatsheet} every bot command"),
                     ("🛋️ The Living Room: hanging out", "{#general} · {#memes} · {#pics} · {#finds} · {#v_couch}"),
                     ("🔬 The Lab: projects 🔒", "{#projects} · {#code} · {#todo} · {#stash} · {#v_cowork}"),
                     ("📚 The Library: papers 🔒", "{#papers} · {#notes} · {#v_reading}"),
                     ("📦 The Thinking Box: brainstorming 🔒", "{#brainstorm} · {#wild} · {#decide} · {#v_brainstorm}"),
                     ("🪟 The Window Perch: research news 🔒", "{#labnews} · {#hotpapers} · {#arxiv} · {#acl} · {#blogs}"),
                     ("🎮 The Playroom: fun & games", "{#games} · {#catch} · {#ytfeed} · {#watch} · {#music} · {#botplay}\n"
                                                       "{#v_games} · {#v_movie} · {#v_radio}"),
                     ("😴 The Nap Spot", "{#v_afk}: anyone idle in a call for 15 minutes gets tucked in here"),
                 ]),
                 dict(title="🎨 Our very own emojis & stickers", thumb="meow_stars", emoji_showcase=True, desc=(
                     "Hand-drawn for this house. Use them anywhere with `:name:`")),
             ]),
        dict(key="roles", type="text", name="🎭┃role-guide", readonly=True,
             topic="Who gets which role, and what each one unlocks 🎭",
             posts=[
                 dict(title="🎭 Who gets which role", thumb="meow_cool", pin=True,
                      desc="Every role, who should get it, and what it unlocks.", fields=[
                     ("🍊 Orange Meow", "**Give to:** you, the orange cat in the server icon\n"
                                       "**Does:** your name color and your own spot at the top of the member list"),
                     ("☁️ Grey Meow", "**Give to:** your friend, the grey cat\n"
                                     "**Does:** their name color and their own spot in the member list"),
                     ("👑 Top Cat", "**Give to:** the server owner only\n"
                                   "**Does:** a crown badge. The owner already has every power, so it's just for show."),
                     ("🛡️ Guardian Cat", "**Give to:** a co-admin you fully trust (your friend)\n"
                                        "**Can:** delete & pin messages, manage threads and events, time out or kick people, "
                                        "mute/move people in calls, make invite links, give the roles listed below this one\n"
                                        "**Can't:** ban anyone, or change server settings, channels or bots"),
                     ("🐾 Meow Crew", "**Give to:** you, your friend, and anyone you're working with\n"
                                     "**Unlocks:** 🔒 The Lab, The Library, The Thinking Box and The Window Perch, "
                                     "plus posting in {#announce}"),
                     ("🐣 Kitten", "**Give to:** guests and casual friends\n"
                                  "**Sees:** only the Front Porch, Living Room, Playroom and Nap Spot. "
                                  "No projects, papers or ideas."),
                     ("📄 Paper Club · 🎮 Game Night · 🚀 Ship Alerts",
                      "**Give to:** whoever wants those pings\n"
                      "**Does:** type @Paper Club to call everyone for a reading session. Same for game nights "
                      "and project launches."),
                     ("🤖 Robo-Kitties", "**Given to:** bots, automatically. Zero powers, it just groups them together."),
                 ]),
                 dict(title="🎁 Starter kits", thumb="paw", pin=True, fields=[
                     ("🍊 You", "Orange Meow · Top Cat · Meow Crew · the pings you want"),
                     ("☁️ Your friend", "Grey Meow · Guardian Cat · Meow Crew · the pings they want"),
                     ("🤝 A project partner", "Meow Crew · the pings they want"),
                     ("🐣 A guest", "Kitten"),
                     ("Good to know", "Only the owner (and Guardian Cats) can make invite links. Someone new who joins "
                                      "sees just the public rooms until you give them a role."),
                 ]),
             ]),
        dict(key="announce", type="text", name="📢┃announce-meow", crew_only=True,
             topic="Big news only: ships, launches, deadlines, paper acceptances 🎉",
             posts=[dict(title="📢 Welcome to #announce-meow", thumb="meow_party", desc=(
                 "The megaphone. **Big news only**, so it never gets buried:\n\n"
                 "🚀 a project shipped, or a milestone hit\n"
                 "📅 a deadline or a call got scheduled\n"
                 "📄 a paper submitted / accepted / rejected (we riot together)\n"
                 "🎉 anything else worth a celebration"),
                 fields=[("Purr-tip", "Start with an emoji. Launching something? Ping {@ship}. "
                                      "Big news gets a {e:meow_party} reaction. That's the law.")])]),
        dict(key="cheatsheet", type="text", name="📖┃bot-cheatsheet", readonly=True,
             topic="Every command for every bot, plus Discord's hidden tricks 📖",
             posts=[
                 dict(title="📖 The Bot Cheatsheet", thumb="meow_nerd", pin=True, desc=(
                     "Every robo-kitty lives in **its own room** and can't see the rest of the house. "
                     "Use each bot in its channel:\n\n"
                     "🐈 **Cat Bot** → {#catch}\n"
                     "🎲 **Dank Memer** → {#games}\n"
                     "🎵 **Jockie Music** → {#music} (+ {#v_radio}, {#v_cowork}, {#v_couch})\n"
                     "🐾 **Cat Courier** (research news) → 🪟 The Window Perch and {#ytfeed}\n"
                     "🤖 any new bot → {#botplay}\n\n"
                     "Type `/` in a bot's channel to see all its commands with descriptions. "
                     "Each bot has its own card below 👇")),
                 dict(title="✨ Discord's own tricks (no bot needed)", thumb="meow_cool", fields=[
                     ("Slash commands", "`/giphy cat` find a GIF · `/shrug` · `/tableflip` · `/unflip` · "
                                        "`/spoiler` · `/me` · `/nick` change your name here"),
                     ("🗳️ Polls", "Click **+** next to the message box → **Create Poll**. Made for {#decide}."),
                     ("🧵 Threads", "Hover a message → **Create Thread** to dig into one idea without flooding the channel."),
                     ("📅 Events", "Click the server name → **Create Event** to schedule a reading session, call or game night."),
                     ("✍️ Formatting", "`**bold**` `*italic*` `__underline__` `~~strike~~` `||spoiler||` `> quote` "
                                      "`# Big title` `-# tiny text`, and \\`\\`\\`py for colorful code blocks"),
                     ("🔎 Finding stuff", "**Ctrl+K** jumps to any channel. Search with `from:` `in:` `has:link` `has:file`."),
                 ]),
                 dict(title="🎮 Activities: games & YouTube inside a call", thumb="meow_party", desc=(
                     "Join a voice channel like {#v_games} or {#v_movie}, then click the 🚀 **rocket** "
                     "(Activities) at the bottom of the call:\n\n"
                     "🍿 **Watch Together**: YouTube in sync, perfect for {#watch}\n"
                     "🃏 card & board games: Poker Night, Chess in the Park, Blazing 8s…\n"
                     "🎨 party games: Sketch Heads, Putt Party, Bobble League…\n\n"
                     "Free, no bot needed. The lineup changes now and then, so anything in the rocket menu goes.")),
                 dict(title="🐈 Cat Bot: gotta catch 'em all", thumb="meow_happy", desc=(
                     "Lives in {#catch}. Every so often a wild cat appears, and the **first** cat to type "
                     "`cat` catches it!"), fields=[
                     ("First time (once)", "Run `/setup` inside {#catch} so cats spawn there."),
                     ("Commands", "`/inventory` your collection · `/leaderboards` who's top cat · "
                                  "`/achievements` · `/help` everything else"),
                     ("Not here yet?", "[Invite Cat Bot](https://catbot.minkos.lol/invite)"),
                 ]),
                 dict(title="🎲 Dank Memer: chaotic fake-coin economy", thumb="meow_sus", desc="Lives in {#games}.", fields=[
                     ("Earn", "`/daily` free coins every day · `/beg` · `/fish` 🎣 · `/hunt` 🏹 · `/dig` ⛏️ · `/crime` (risky!)"),
                     ("Play", "`/blackjack` · `/highlow` · `/meme` for a random meme"),
                     ("Stuff", "`/balance` · `/inventory` · `/pets view` · `/pets care`"),
                     ("Note", "Fishing and hunting need gear from the shop first."),
                     ("Not here yet?", "[Invite Dank Memer](https://discord.com/oauth2/authorize?client_id=270904126974590976&scope=bot%20applications.commands&permissions=105495522496)"),
                 ]),
                 dict(title="🐾 Cat Courier: research news, delivered", thumb="meow_shock", desc=(
                     "Not a bot that lives here: a little mail-cat that runs on GitHub every hour and drops new posts "
                     "into the 🪟 Window Perch and {#ytfeed}. It can only post. It can't read, ping or change anything."),
                     fields=[
                         ("Where things land",
                          "{#labnews} lab blogs · {#hotpapers} trending papers · {#arxiv} arXiv picks · "
                          "{#acl} ACL Anthology · {#blogs} research blogs · {#ytfeed} YouTube"),
                         ("➕ Add a feed or YouTube channel",
                          "On GitHub, open the **cat-courier** repo → `feeds.json` → ✏️ → copy one line, change its "
                          "`name`, `url` and `channel` → **Commit changes**.\n"
                          "YouTube url: `https://www.youtube.com/feeds/videos.xml?channel_id=ID` (find the ID: channel → "
                          "**About** → **Share channel** → **Copy channel ID**)"),
                         ("🎯 Tune the arXiv picks",
                          "In `feeds.json`, edit the arXiv `keywords` list, or change `cs.CL+cs.AI+cs.LG` to your fields."),
                         ("🔎 Search papers / 🎯 follow keywords",
                          "GitHub → **Actions** → **Cat Courier** → **Run workflow** → pick *search papers* or "
                          "*follow keywords*, type keywords. Results land in {#radar}."),
                         ("⚡ Post right now", "Same form → *check feeds now*"),
                         ("⚠️ Never kick Meow Butler", "It owns the courier's webhooks. If it leaves, Discord deletes "
                                                      "them and the feeds stop."),
                     ]),
                 dict(title="🎵 Jockie Music: tunes for co-working", thumb="meow_blep", desc=(
                     "Join a voice channel first ({#v_radio} is made for it), then type in {#music}:"), fields=[
                     ("Controls", "`m!play <song name or link>` · `m!pause` · `m!skip` · `m!leave`"),
                     ("Extras", "`m!now playing` · `m!shuffle` · `m!repeat current` / `m!repeat queue` / "
                                "`m!repeat disable` · `m!lyrics` · `m!help` for the full list"),
                     ("Note", "Works with Spotify, SoundCloud, Deezer, Apple Music and Bandcamp links. "
                              "YouTube links usually don't work for music bots anymore."),
                     ("Not here yet?", "[Invite Jockie Music](https://top.gg/bot/411916947773587456)"),
                 ]),
             ]),
    ]),
    dict(name="🛋️ The Living Room", color=0xF7A8B8, channels=[
        dict(key="general", type="text", name="💬┃general-meowing",
             topic="The main hangout. Life updates, random thoughts, 2am rants. If it fits, it sits 🐾",
             posts=[dict(title="💬 Welcome to #general-meowing", thumb="meow_happy", desc=(
                 "The main hangout spot. Life updates, random thoughts, \"did you see this??\", "
                 "2am rants: all welcome. If it doesn't fit anywhere else, it fits here. "
                 "**If it fits, it sits.**"), fields=[
                 ("Purr-tips", "🧵 Start a thread when a topic gets long\n"
                               "{e:fish} Bring the other cat a fish now and then (a nice message counts)")])]),
        dict(key="memes", type="text", name="😹┃memes-and-purrs",
             topic="Memes, jokes, cursed cat pics, zoomies 😹",
             posts=[dict(title="😹 Welcome to #memes-and-purrs", thumb="meow_blep", desc=(
                 "Memes, jokes, reaction GIFs, cursed cat photos. **Zero productivity allowed.**\n\n"
                 "When in doubt, `/giphy cat` is always the right answer."))]),
        dict(key="pics", type="text", name="📸┃snapshots",
             topic="Photos of life: desks, food, trips, and (obviously) cats 📸",
             posts=[dict(title="📸 Welcome to #snapshots", thumb="meow_stars", desc=(
                 "Show the other cat what you're up to: desk setups, food, trips, pets, sunsets, "
                 "whiteboards covered in scribbles… Proof of life, basically."))]),
        dict(key="finds", type="text", name="🔗┃cool-finds",
             topic="Cool links, tools, articles and videos worth a look 🔗",
             posts=[dict(title="🔗 Welcome to #cool-finds", thumb="meow_shock", desc=(
                 "Found a cool tool, article, repo, website or video? Drop it here with **one line on why "
                 "it's cool**.\n\nPapers go to {#papers}, project resources go to {#stash}, "
                 "videos to watch together go to {#watch}."))]),
        dict(key="v_couch", type="voice", name="🛋️ Cozy Couch",
             posts=[dict(title="🛋️ The Cozy Couch", thumb="meow_happy", desc=(
                 "The default hangout call. Hop in to chat, catch up, or just sit together in silence, "
                 "like cats do."))]),
    ]),
    dict(name="🔬 The Lab", color=0x7FD1B9, private=True, channels=[
        dict(key="projects", type="forum", name="🚀┃project-hub",
             topic="One post per project. Tag it, update it, ship it 🚀",
             tags=[("Idea", "💡"), ("Active", "🟢"), ("Napping", "💤"), ("Stuck", "🆘"), ("Shipped", "✅")],
             posts=[dict(title="📌 How the project hub works", thumb="meow_cool", desc=(
                 "Every project gets **its own post** here, so nothing gets lost in chat.\n\n"
                 "**Starting a project:** click **New Post**, name it, and write:\n"
                 "> 🎯 **Goal**: what are we making?\n"
                 "> 🧩 **Plan**: the first few steps\n"
                 "> 🔗 **Links**: repo, doc, designs…\n\n"
                 "Then pick a tag: 💡 Idea · 🟢 Active · 💤 Napping · 🆘 Stuck · ✅ Shipped\n\n"
                 "**Updating:** reply in the post with progress and switch the tag as it moves along. "
                 "Finished? Tag it ✅ **Shipped** and announce it in {#announce} {e:meow_party}"))],
             starters=[dict(name="🏠 Project #0: build our cat house", tags=["Shipped"], desc=(
                 "🎯 **Goal**: a cozy Discord home for two cats\n"
                 "🧩 **Done**: channels, roles, custom emojis & stickers, bots, pinned guides\n"
                 "✅ **Status**: shipped! The first of many {e:meow_party}"))]),
        dict(key="code", type="text", name="🪵┃scratching-post",
             topic="Code, bugs, tech talk. Sharpen your claws here 🪵",
             posts=[dict(title="🪵 Welcome to the #scratching-post", thumb="meow_angry", desc=(
                 "Cats sharpen their claws on scratching posts. We sharpen code here.\n\n"
                 "Share snippets, error messages, screenshots and architecture doodles. "
                 "When a bug makes you {e:meow_angry}, this is where you bring it."), fields=[
                 ("Purr-tip", "Wrap code in a code block so it's readable and colorful:\n"
                              "\\`\\`\\`py\nprint(\"meow\")\n\\`\\`\\`\n(swap `py` for `js`, `cpp`, `bash`…)")])]),
        dict(key="todo", type="text", name="✅┃todo-yarn",
             topic="Who's doing what, by when. Untangle the yarn ✅",
             posts=[dict(title="✅ Welcome to #todo-yarn", thumb="yarn", desc=(
                 "Our shared to-do list. One task per message, like:\n"
                 "`[ ] write the intro · @cat · by friday`\n\n"
                 "React as it moves along: 👀 on it · ✅ done · ❌ dropped\n\n"
                 "Once a week, clear out the done ones and give yourselves a head pat {e:meow_stars}"))]),
        dict(key="stash", type="text", name="🐟┃resource-stash",
             topic="Docs, datasets, tutorials and tools we'll need again 🐟",
             posts=[dict(title="🐟 Welcome to the #resource-stash", thumb="fish", desc=(
                 "Our stash of tasty fish: resources we'll want again later. Docs, datasets, tutorials, "
                 "APIs, templates, design assets…\n\n"
                 "Tip: pin the really important ones (right-click → **Pin Message**)."))]),
        dict(key="v_cowork", type="voice", name="💻 Co-Working Cat Tree",
             posts=[dict(title="💻 The Co-Working Cat Tree", thumb="meow_nerd", desc=(
                 "Work together in a call, camera optional. Share your screen to pair-program, or just keep "
                 "each other company while you both focus. Want music? Ask Jockie in {#music}."))]),
    ]),
    dict(name="📚 The Library", color=0xA0C4FF, private=True, channels=[
        dict(key="papers", type="forum", name="📚┃paper-shelf",
             topic="One post per paper: summary, thoughts, and roasts 📚",
             tags=[("To Read", "📥"), ("Reading", "📖"), ("Read", "✅"), ("Must Read", "⭐"),
                   ("Mind-Blown", "🤯"), ("Meh", "🗑️")],
             posts=[dict(title="📌 How the paper shelf works", thumb="meow_nerd", desc=(
                 "**One post = one paper.** Title it with the paper's name, paste the link, then pick a tag:\n"
                 "📥 To Read · 📖 Reading · ✅ Read · ⭐ Must Read · 🤯 Mind-Blown · 🗑️ Meh\n\n"
                 "After reading, reply in the post with a quick review:\n"
                 "> 🧠 **Big idea** (one sentence)\n"
                 "> 👍 **What's good**\n"
                 "> 🤔 **What's sus**\n"
                 "> 💡 **Could we use it?**\n\n"
                 "Longer notes go to {#notes}. Fresh papers fly past the 🪟 Window Perch every day: "
                 "{#hotpapers}, {#arxiv} and {#acl}."))]),
        dict(key="notes", type="text", name="📝┃reading-notes",
             topic="Highlights, quotes, summaries and 'wait, what?' moments 📝",
             posts=[dict(title="📝 Welcome to #reading-notes", thumb="meow_nerd", desc=(
                 "Your highlighter. Drop quotes, figures, summaries and the confusing bits while you read.\n\n"
                 "Start each note with the **paper name in bold** so we can find it later "
                 "(search: `in:reading-notes`)."))]),
        dict(key="v_reading", type="voice", name="🤫 Quiet Reading Nook",
             posts=[dict(title="🤫 The Quiet Reading Nook", thumb="meow_sleepy", desc=(
                 "Silent reading sessions. Join, mute, read the same paper, then unmute to discuss. "
                 "Ping {@paper} to gather everyone.\n\n"
                 "Try a cat-pomodoro: **25 min** of reading, **5 min** of chatting and stretching."))]),
    ]),
    dict(name="📦 The Thinking Box", color=0xFFD166, private=True, channels=[
        dict(key="brainstorm", type="text", name="💡┃brain-purrs",
             topic="Brain dump zone. Ideas first, judgment later 💡",
             posts=[dict(title="💡 Welcome to #brain-purrs", thumb="meow_idea", desc=(
                 "Cats think best inside boxes, so here's ours. Dump ideas here, raw and unfiltered.\n\n"
                 "**Rules of the box:**\n"
                 "1. Quantity over quality\n"
                 "2. \"Yes, and…\" instead of \"no, but…\"\n"
                 "3. React 💡 on ideas worth exploring\n\n"
                 "When an idea gets 💡 from both cats, give it a post in {#projects}."))]),
        dict(key="wild", type="text", name="🌙┃3am-ideas",
             topic="Unhinged ideas, shower thoughts, million-dollar schemes 🌙",
             posts=[dict(title="🌙 Welcome to #3am-ideas", thumb="meow_sus", desc=(
                 "For ideas that are probably terrible but *what if they aren't?* Shower thoughts, "
                 "startup schemes, \"what if cats could…\". No pressure, no follow-up required."))]),
        dict(key="decide", type="text", name="🗳️┃decide-a-meow",
             topic="Can't agree? Make a poll and let fate decide 🗳️",
             posts=[dict(title="🗳️ Welcome to #decide-a-meow", thumb="paw", desc=(
                 "Stuck between options? Create a **poll** (click **+** → **Create Poll**). For bigger "
                 "decisions, list pros and cons in a 🧵 thread.\n\n"
                 "Two cats, two votes. Ties are settled by whoever brings snacks."))]),
        dict(key="v_brainstorm", type="voice", name="🧠 Brainstorm Box",
             posts=[dict(title="🧠 The Brainstorm Box", thumb="meow_idea", desc=(
                 "Talk ideas out loud. Share your screen with a whiteboard (Excalidraw, tldraw, Miro…), "
                 "sketch, argue, repeat. Write the winners down in {#brainstorm} before you forget!"))]),
    ]),
    dict(name="🪟 The Window Perch", color=0x6EC3E8, private=True, channels=[
        dict(key="labnews", type="text", name="🧪┃ai-lab-news", readonly=True, courier="lab_news",
             topic="Fresh posts from Anthropic, OpenAI, DeepMind, Google, Meta, Mistral and Hugging Face 🧪",
             posts=[dict(title="🧪 Welcome to #ai-lab-news", thumb="meow_shock", desc=(
                 "Cats love watching birds from the window. We watch AI labs. New posts land here every hour, "
                 "carried by the 🐾 Cat Courier:\n\n"
                 "**Anthropic** (news, research, engineering) · **OpenAI** · **Google DeepMind** · "
                 "**Google Research** · **Meta AI** · **Mistral** · **Hugging Face** · **Thinking Machines**\n\n"
                 "Worth a deep dive? Start a 🧵 thread on it, or give it a post in {#papers}."))]),
        dict(key="hotpapers", type="text", name="🔥┃hot-papers", readonly=True, courier="hot_papers",
             topic="Today's trending AI papers from Hugging Face Daily Papers 🔥",
             posts=[dict(title="🔥 Welcome to #hot-papers", thumb="meow_party", desc=(
                 "Each day's trending AI papers from **Hugging Face Daily Papers**, as one tidy list.\n\n"
                 "Spot a gem? ⭐ it and open a post in {#papers}. Reading it together? Ping {@paper}."))]),
        dict(key="arxiv", type="text", name="📰┃arxiv-feed", readonly=True, courier="arxiv",
             topic="Daily arXiv picks from cs.CL, cs.AI and cs.LG, filtered by our keywords 📰",
             posts=[dict(title="📰 Welcome to #arxiv-feed", thumb="meow_nerd", desc=(
                 "Once a day: the new arXiv papers in **cs.CL, cs.AI and cs.LG**, filtered by our keywords "
                 "(LLMs, reasoning, alignment, interpretability, agents, retrieval…), so it's ~25 picks "
                 "instead of ~750.\n\n"
                 "Change the keywords or fields in the courier's `feeds.json` (how-to in {#cheatsheet})."))]),
        dict(key="acl", type="text", name="🏛️┃acl-anthology", readonly=True, courier="acl",
             topic="New papers and news from the ACL Anthology 🏛️",
             posts=[dict(title="🏛️ Welcome to #acl-anthology", thumb="meow_nerd", desc=(
                 "New papers added to the **ACL Anthology**, posted as one list per batch, so a whole "
                 "conference landing at once doesn't flood us. Anthology news shows up here too.\n\n"
                 "Found one for the shelf? Give it a post in {#papers}."))]),
        dict(key="blogs", type="text", name="✍️┃research-blogs", readonly=True, courier="blogs",
             topic="Long reads: Lil'Log, BAIR, Simon Willison, Ahead of AI, Import AI, The Gradient ✍️",
             posts=[dict(title="✍️ Welcome to #research-blogs", thumb="meow_stars", desc=(
                 "Long reads from people worth reading:\n\n"
                 "**Lil'Log** (Lilian Weng) · **BAIR Blog** · **Simon Willison** · **Ahead of AI** "
                 "(Sebastian Raschka) · **Import AI** (Jack Clark) · **The Gradient**\n\n"
                 "Perfect weekend reading with a cup of something warm {e:meow_sleepy}"))]),
        dict(key="radar", type="text", name="🎯┃radar", readonly=True, courier="radar",
             topic="Your paper searches and followed keywords 🎯 (GitHub → Actions → Cat Courier → Run workflow)",
             posts=[dict(title="🎯 Welcome to your radar", thumb="meow_idea", desc=(
                 "Your personal research radar: papers you search for, and everything matching the keywords you "
                 "follow, land here. You steer it from a form on GitHub."))]),
    ]),
    dict(name="🎮 The Playroom", color=0xC3A6FF, channels=[
        dict(key="games", type="text", name="🎲┃game-zone",
             topic="Dank Memer lives here: fish, hunt, and gamble fake coins 🎲",
             posts=[dict(title="🎲 Welcome to the #game-zone", thumb="meow_party", desc=(
                 "Text games and chaos with **Dank Memer**. Start with `/daily`, then try `/fish`, "
                 "`/hunt` and `/blackjack`. Full list in {#cheatsheet}.\n\n"
                 "For real games (poker, chess, mini golf…), hop into {#v_games} and click the 🚀 rocket. "
                 "Ping {@game} to round everyone up."))]),
        dict(key="catch", type="text", name="🐈┃cat-catching",
             topic="Wild cats spawn here. First to type `cat` wins 🐈",
             posts=[dict(title="🐈 Welcome to #cat-catching", thumb="meow_happy", desc=(
                 "A wild cat appears!! The **first** one to type `cat` catches it. Collect them all, "
                 "climb the leaderboard and unlock achievements.\n\n"
                 "First time? Run `/setup` here once so Cat Bot knows where to spawn cats."))]),
        dict(key="ytfeed", type="text", name="📺┃youtube-feed", readonly=True, courier="youtube",
             topic="New uploads from our favorite YouTube channels 📺",
             posts=[dict(title="📺 Welcome to #youtube-feed", thumb="meow_cool", desc=(
                 "New videos land here every hour, carried by the 🐾 Cat Courier:\n\n"
                 "**Anthropic** · **Two Minute Papers** · **3Blue1Brown** · **Andrej Karpathy** · "
                 "**AI Explained** · **Yannic Kilcher** · **Welch Labs** · **Machine Learning Street Talk**\n\n"
                 "Want to watch one together? Post it in {#watch}. Add a channel: see {#cheatsheet}."))]),
        dict(key="watch", type="text", name="🍿┃watch-later",
             topic="Videos to watch together: the movie night queue 🍿",
             posts=[dict(title="🍿 Welcome to #watch-later", thumb="meow_stars", desc=(
                 "Share YouTube videos, talks and trailers to watch together. React 🍿 on the ones you "
                 "want to watch next.\n\n"
                 "Showtime: join {#v_movie} → click the 🚀 rocket → **Watch Together** → add the links."))]),
        dict(key="music", type="text", name="🎵┃music-requests",
             topic="Song requests for Jockie Music 🎵",
             posts=[dict(title="🎵 Welcome to #music-requests", thumb="meow_blep", desc=(
                 "Requests for **Jockie Music**. Join a voice channel first ({#v_radio}), then:\n"
                 "`m!play <song name or link>`\n\n"
                 "Controls: `m!pause` · `m!skip` · `m!leave`. More in {#cheatsheet}."))]),
        dict(key="botplay", type="text", name="🤖┃bot-playground",
             topic="New bots live here until they get their own room 🤖",
             posts=[dict(title="🤖 Welcome to the #bot-playground", thumb="meow_cool", desc=(
                 "Trying out a new bot? This is its room.\n\n"
                 "Every bot in this house is locked to its own channel so it can't wander around. "
                 "To house a new bot by hand: open the channel's settings → **Permissions** → add the bot's "
                 "role → ✅ **View Channel**. On channels it shouldn't see, set ❌ **View Channel**."))]),
        dict(key="v_games", type="voice", name="🎮 Game Night",
             posts=[dict(title="🎮 Game Night", thumb="meow_party", desc=(
                 "Click the 🚀 **rocket** at the bottom of the call for Activities: poker, chess, "
                 "mini golf, drawing games and more. Loser buys the next round of treats."))]),
        dict(key="v_movie", type="voice", name="🍿 Movie Night",
             posts=[dict(title="🍿 Movie Night", thumb="meow_stars", desc=(
                 "🚀 rocket → **Watch Together** → paste YouTube links from {#watch}. "
                 "Popcorn not included."))]),
        dict(key="v_radio", type="voice", name="🎧 Purr-Radio",
             posts=[dict(title="🎧 Purr-Radio", thumb="meow_blep", desc=(
                 "The music room. Join, then type `m!play <song>` in {#music} and Jockie Music joins you."))]),
    ]),
    dict(name="😴 The Nap Spot", color=0x9AA5B1, channels=[
        dict(key="v_afk", type="voice", name="💤 AFK Nap",
             posts=[dict(title="💤 The AFK Nap", thumb="meow_sleepy", desc=(
                 "Idle in a call for 15 minutes? You get gently carried here to nap. Shhh. {e:meow_sleepy}"))]),
    ]),
]
