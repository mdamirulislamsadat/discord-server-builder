"""Builds (or re-syncs) the meow & meow Discord server from layout.py.

    .venv\\Scripts\\python build.py                  build / update everything
    .venv\\Scripts\\python build.py --check          only show what the bot can see
    .venv\\Scripts\\python build.py --audit          show what every bot and role can actually do
    .venv\\Scripts\\python build.py --rebuild-roles  delete and recreate our roles in the right order

Safe to re-run: it updates what's already there instead of duplicating it.
Run it again after inviting new bots and it locks each one into its own channels.
"""
import hashlib
import json
import logging
import os
import re
import sys
import traceback
from pathlib import Path

import discord
from dotenv import load_dotenv

import layout as L
from art import STICKERS

HERE = Path(__file__).parent
ASSETS = HERE / "assets"
STATE_FILE = HERE / ".state.json"
WEBHOOKS_FILE = HERE / "courier_webhooks.secret.json"  # goes into the GitHub secret, never into the repo
REASON = "meow & meow server builder"
AFK_TIMEOUT = 900

# Server-wide powers a third-party bot keeps; everything else (admin, kick, ban, manage...) is removed.
SAFE_BOT_PERMS = discord.Permissions(
    view_channel=True, send_messages=True, send_messages_in_threads=True, embed_links=True,
    attach_files=True, read_message_history=True, add_reactions=True, use_external_emojis=True,
    use_external_stickers=True, use_application_commands=True, connect=True, speak=True,
    use_voice_activation=True,
)
# What a bot gets inside its own rooms. Never invites, @everyone pings, webhooks or deleting messages,
# so a hacked bot can't let strangers in, spam pings, or leave a backdoor webhook behind.
NO_ABUSE = dict(create_instant_invite=False, mention_everyone=False, manage_webhooks=False, manage_messages=False)
TEXT_ROOM = dict(
    view_channel=True, send_messages=True, send_messages_in_threads=True, embed_links=True,
    attach_files=True, read_message_history=True, add_reactions=True, use_external_emojis=True, **NO_ABUSE,
)
VOICE_ROOM = dict(
    view_channel=True, connect=True, speak=True, use_voice_activation=True,
    send_messages=True, embed_links=True, read_message_history=True, **NO_ABUSE,
)
KEEP_OUT = discord.PermissionOverwrite(view_channel=False, connect=False)

PERM_TEXT = {  # plain-English names for the owner handbook
    "administrator": "Administrator (everything)", "manage_guild": "change server settings", "manage_roles": "manage roles",
    "manage_channels": "manage channels", "kick_members": "kick", "ban_members": "ban", "moderate_members": "time out",
    "manage_messages": "delete others' messages", "pin_messages": "pin messages", "manage_threads": "manage threads",
    "manage_nicknames": "change others' nicknames", "manage_events": "manage events", "create_events": "create events",
    "manage_expressions": "manage emojis & stickers", "create_expressions": "add emojis & stickers",
    "manage_webhooks": "manage webhooks", "view_audit_log": "view audit log", "view_guild_insights": "view insights",
    "mention_everyone": "ping @everyone", "create_instant_invite": "create invites", "mute_members": "mute in calls",
    "deafen_members": "deafen in calls", "move_members": "move people between calls", "view_channel": "see channels",
    "send_messages": "send messages", "send_messages_in_threads": "talk in threads",
    "create_public_threads": "create threads", "create_private_threads": "create private threads",
    "embed_links": "link previews", "attach_files": "upload files", "add_reactions": "react",
    "use_external_emojis": "use other servers' emojis", "use_external_stickers": "use other servers' stickers",
    "read_message_history": "read history", "use_application_commands": "use slash commands", "connect": "join calls",
    "speak": "talk in calls", "stream": "share screen/video", "use_voice_activation": "voice activity",
    "use_embedded_activities": "start Activities", "change_nickname": "change own nickname",
    "send_voice_messages": "send voice messages", "send_polls": "create polls", "use_soundboard": "use soundboard",
    "use_external_sounds": "use other servers' sounds", "request_to_speak": "request to speak",
    "send_tts_messages": "send text-to-speech", "priority_speaker": "priority speaker", "use_external_apps": "use external apps",
}


def perm_names(perms):
    return [PERM_TEXT.get(name, name.replace("_", " ")) for name, on in perms if on]


def chunk_posts(title, desc, fields, thumb, pin=False):
    """Splits handbook fields into embeds that fit Discord's limits (1024 per field, ~6000 per embed)."""
    flat = []
    for name, value in fields:
        parts, cur = [], ""
        for line in value.split("\n"):
            if cur and len(cur) + len(line) + 1 > 950:
                parts.append(cur)
                cur = ""
            cur = f"{cur}\n{line}" if cur else line
        parts.append(cur)
        flat += [(name if i == 0 else f"{name} (cont.)", p[:1024]) for i, p in enumerate(parts)]
    groups, cur, size = [], [], len(title) + len(desc)
    for name, value in flat:
        if cur and (len(cur) >= 25 or size + len(name) + len(value) > 4800):
            groups.append(cur)
            cur, size = [], len(title) + 10
        cur.append((name, value))
        size += len(name) + len(value)
    groups.append(cur)
    return [dict(title=title if i == 0 else f"{title} (cont.)", desc=desc if i == 0 else "", fields=f,
                 thumb=thumb if i == 0 else None, pin=pin and i == 0) for i, f in enumerate(groups)]


def say(icon, msg):
    print(f"{icon} {msg}", flush=True)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def norm(name: str) -> str:
    return name.replace("️", "").lower()


def load_state():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


class Builder:
    def __init__(self, client: discord.Client, guild: discord.Guild):
        self.client, self.guild = client, guild
        self.state = load_state()
        if self.state.get("guild_id") not in (None, guild.id):
            self.state = {}
        self.state["guild_id"] = guild.id
        self.roles: dict[str, discord.Role] = {}
        self.chans: dict[str, discord.abc.GuildChannel] = {}
        self.specs: dict[str, tuple[dict, dict]] = {}
        self.emojis: dict[str, discord.Emoji] = {}
        self.notes: list[str] = []

    def save(self):
        STATE_FILE.write_text(json.dumps(self.state, indent=2), encoding="utf-8")

    def note(self, msg):
        self.notes.append(msg)
        say("⚠️ ", msg)

    async def run(self):
        say("🐾", f"building '{self.guild.name}'")
        try:
            await self.dress_up_bot()
            await self.cleanup_defaults()
            if "--rebuild-roles" in sys.argv:
                await self.delete_roles()
            await self.ensure_roles()
            await self.ensure_emojis()
            await self.ensure_stickers()
            await self.ensure_channels()
            await self.fix_order()
            self.save()
            await self.server_settings()
            await self.assign_member_roles()
            await self.ensure_webhooks()
            missing = await self.lock_bots()  # before the guides, so the handbook shows the final state
            await self.post_guides()
            self.state["built"] = True
        finally:
            self.save()
        self.summary(missing)

    # ------------------------------------------------------------ identity

    async def dress_up_bot(self):
        user = self.client.user
        avatar = (ASSETS / "icon.png").read_bytes()
        changes = {}
        if user.name != L.BOT_NAME:
            changes["username"] = L.BOT_NAME
        if self.state.get("avatar_sha") != sha(avatar):
            changes["avatar"] = avatar
        if not changes:
            return
        try:
            await user.edit(**changes)
            self.state["avatar_sha"] = sha(avatar)
            say("🎩", f"the builder bot is now '{L.BOT_NAME}' with a cat avatar")
        except discord.HTTPException as e:
            self.note(f"couldn't rename the bot / set its avatar ({e.text}); not important")

    # ------------------------------------------------------------ cleanup

    async def cleanup_defaults(self):
        """First run only: remove the #general / General channels Discord makes for new servers."""
        if self.state.get("built"):
            return
        gone = set()
        for ch in list(self.guild.channels):
            cat = ch.category.name.lower() if ch.category else None
            if (isinstance(ch, discord.TextChannel) and ch.name == "general" and cat in (None, "text channels")) or \
               (isinstance(ch, discord.VoiceChannel) and ch.name == "General" and cat in (None, "voice channels")):
                await ch.delete(reason=REASON)
                gone.add(ch.id)
                say("🧹", f"removed Discord's default channel '{ch.name}'")
        for cat in list(self.guild.categories):
            left = [c for c in self.guild.channels if c.category_id == cat.id and c.id not in gone]
            if cat.name.lower() in ("text channels", "voice channels") and not left:
                await cat.delete(reason=REASON)
                say("🧹", f"removed empty default category '{cat.name}'")

    # ------------------------------------------------------------ roles

    async def delete_roles(self):
        """Discord gives every new role the same position, so their order comes from creation time.
        Deleting and recreating ours in layout order is the only way a bot can fix that."""
        names = {s["name"] for s in L.ROLES}
        ids = set(self.state.get("roles", {}).values())
        for role in await self.guild.fetch_roles():
            if not role.managed and not role.is_default() and (role.id in ids or role.name in names):
                await role.delete(reason=REASON)
                say("🗑️ ", f"deleted role {role.name} (recreating it in the right order)")
        self.state["roles"] = {}

    async def ensure_roles(self):
        ids = self.state.setdefault("roles", {})
        existing = {r.id: r for r in await self.guild.fetch_roles()}  # the cache lags behind role changes
        for spec in L.ROLES:
            role = existing.get(ids.get(spec["key"], 0)) or next(
                (r for r in existing.values() if r.name == spec["name"] and not r.managed), None)
            want = dict(name=spec["name"], colour=discord.Colour(spec["color"]), hoist=spec.get("hoist", False),
                        mentionable=spec.get("mentionable", False), permissions=self.perms(spec.get("perms", [])))
            if role is None:
                role = await self.guild.create_role(**want, reason=REASON)
                say("🎭", f"created role {spec['name']}")
            elif any(getattr(role, k) != v for k, v in want.items()):
                try:
                    role = await role.edit(**want, reason=REASON) or role
                    say("✏️ ", f"updated role {spec['name']}")
                except discord.Forbidden:
                    self.note(f"couldn't update role '{role.name}': in Server Settings → Roles, drag "
                              f"'{L.BOT_NAME}' to the very top, then run the builder again")
            ids[spec["key"]] = role.id
            self.roles[spec["key"]] = role
        fresh = {r.id: r for r in await self.guild.fetch_roles()}
        wanted = [fresh.get(self.roles[s["key"]].id, self.roles[s["key"]]) for s in L.ROLES]
        if sorted(wanted, reverse=True) != wanted:  # Role ordering also handles tied positions
            base = min(r.position for r in wanted)
            target = {r: base + len(wanted) - 1 - i for i, r in enumerate(wanted)}
            try:
                await self.guild.edit_role_positions(target, reason=REASON)
            except discord.HTTPException as e:
                self.note(f"couldn't sort the roles ({e.text}); run build.py --rebuild-roles to fix the order")

    def perms(self, names):
        unknown = [n for n in names if n not in discord.Permissions.VALID_FLAGS]
        if unknown:
            say("ℹ️ ", f"this discord.py doesn't know {', '.join(unknown)}; skipped")
        return discord.Permissions(**{n: True for n in names if n in discord.Permissions.VALID_FLAGS})

    # ------------------------------------------------------------ emojis & stickers

    async def ensure_emojis(self):
        existing = {e.name: e for e in self.guild.emojis}
        hashes = self.state.setdefault("emoji_sha", {})
        for name in [n for n in hashes if not (ASSETS / "emojis" / f"{n}.png").exists()]:  # art we retired
            if name in existing:
                await existing.pop(name).delete(reason=REASON)
                say("🗑️ ", f"removed retired emoji :{name}:")
            hashes.pop(name)
        count = len(existing)
        for path in sorted((ASSETS / "emojis").glob("*.png")):
            name, data = path.stem, path.read_bytes()
            emoji = existing.get(name)
            if emoji and hashes.get(name) not in (None, sha(data)):
                await emoji.delete(reason=REASON)  # artwork changed: replace it
                emoji, count = None, count - 1
            if emoji is None:
                if count >= self.guild.emoji_limit:
                    self.note(f"emoji slots full ({self.guild.emoji_limit}); skipped :{name}:")
                    continue
                emoji = await self.guild.create_custom_emoji(name=name, image=data, reason=REASON)
                count += 1
                say("😺", f"added emoji :{name}:")
            hashes[name] = sha(data)
            self.emojis[name] = emoji

    async def ensure_stickers(self):
        existing = {s.name for s in await self.guild.fetch_stickers()}
        count = len(existing)
        for stem, (name, emoji, desc) in STICKERS.items():
            if name in existing:
                continue
            if count >= self.guild.sticker_limit:
                self.note(f"sticker slots full ({self.guild.sticker_limit}); skipped '{name}'")
                continue
            try:
                await self.guild.create_sticker(name=name, description=desc, emoji=emoji, reason=REASON,
                                                file=discord.File(ASSETS / "stickers" / f"{stem}.png"))
                count += 1
                say("🏷️ ", f"added sticker '{name}'")
            except discord.HTTPException as e:
                self.note(f"couldn't add sticker '{name}' ({e.text})")

    # ------------------------------------------------------------ channels

    async def ensure_channels(self):
        cat_ids = self.state.setdefault("categories", {})
        ch_ids = self.state.setdefault("channels", {})
        for cat_spec in L.CATEGORIES:
            cat = self.guild.get_channel(cat_ids.get(cat_spec["name"], 0)) or next(
                (c for c in self.guild.categories if norm(c.name) == norm(cat_spec["name"])), None)
            if cat is None:
                cat = await self.guild.create_category(cat_spec["name"], reason=REASON)
                say("📁", f"created category {cat_spec['name']}")
            elif cat.name != cat_spec["name"]:
                await cat.edit(name=cat_spec["name"], reason=REASON)
            cat_ids[cat_spec["name"]] = cat.id
            await self.house_perms(cat, {}, cat_spec)  # so channels added here later start out private too
            for spec in cat_spec["channels"]:
                ch = await self.ensure_channel(cat, spec, ch_ids.get(spec["key"], 0))
                ch_ids[spec["key"]] = ch.id
                self.chans[spec["key"]] = ch
                self.specs[spec["key"]] = (spec, cat_spec)
                await self.house_perms(ch, spec, cat_spec)

    async def ensure_channel(self, cat, spec, known_id):
        ch = self.guild.get_channel(known_id) or next(
            (c for c in self.guild.channels
             if not isinstance(c, discord.CategoryChannel) and norm(c.name) == norm(spec["name"])), None)
        if ch is None:
            ch = await self.create_channel(cat, spec)
            say("➕", f"created {spec['type']} channel {spec['name']}")
            return ch
        changes = {}
        if ch.category_id != cat.id:
            changes["category"] = cat
        if norm(ch.name) != norm(spec["name"]):
            changes["name"] = spec["name"]
        if spec.get("topic") and hasattr(ch, "topic") and ch.topic != spec["topic"]:
            changes["topic"] = spec["topic"]
        if isinstance(ch, discord.ForumChannel) and spec.get("tags"):
            have = {t.name for t in ch.available_tags}
            extra = [discord.ForumTag(name=n, emoji=discord.PartialEmoji(name=e)) for n, e in spec["tags"] if n not in have]
            if extra:
                changes["available_tags"] = list(ch.available_tags) + extra
        if changes:
            await ch.edit(**changes, reason=REASON)
            say("✏️ ", f"updated {spec['name']} ({', '.join(changes)})")
        return ch

    async def fix_order(self):
        """New channels land at the bottom of their category; put everything back in layout order."""
        fresh = {c.id: c for c in await self.guild.fetch_channels()}
        text_like = (discord.TextChannel, discord.ForumChannel)
        for i, cat_spec in enumerate(L.CATEGORIES):
            for kinds in (text_like, (discord.VoiceChannel,)):
                want = [fresh[self.chans[s["key"]].id] for s in cat_spec["channels"]
                        if isinstance(fresh.get(self.chans[s["key"]].id), kinds)]
                if want and sorted(want, key=lambda c: (c.position, c.id)) != want:
                    base = min(c.position for c in want)
                    await self.guild._state.http.bulk_channel_update(
                        self.guild.id, [{"id": c.id, "position": base + n} for n, c in enumerate(want)], reason=REASON)
                    say("↕️ ", f"sorted channels in {cat_spec['name']}")
        cats = [fresh[self.state["categories"][c["name"]]] for c in L.CATEGORIES]
        if sorted(cats, key=lambda c: (c.position, c.id)) != cats:
            await self.guild._state.http.bulk_channel_update(
                self.guild.id, [{"id": c.id, "position": n} for n, c in enumerate(cats)], reason=REASON)
            say("↕️ ", "sorted the categories")

    async def create_channel(self, cat, spec):
        if spec["type"] == "voice":
            return await self.guild.create_voice_channel(spec["name"], category=cat, reason=REASON)
        if spec["type"] == "forum":
            try:
                return await self.guild.create_forum(
                    spec["name"], category=cat, topic=spec.get("topic"), reason=REASON,
                    available_tags=[discord.ForumTag(name=n, emoji=discord.PartialEmoji(name=e)) for n, e in spec["tags"]],
                    default_reaction_emoji="🐾", default_layout=discord.ForumLayoutType.list_view)
            except discord.HTTPException as e:
                self.note(f"Discord wouldn't make {spec['name']} a forum ({e.text}); made it a text channel")
        return await self.guild.create_text_channel(spec["name"], category=cat, topic=spec.get("topic"), reason=REASON)

    async def house_perms(self, ch, spec, cat_spec):
        """Private categories: only Meow Crew sees them. Read-only: only the house (and bots in their rooms) post."""
        private = cat_spec.get("private", False)
        everyone, crew = discord.PermissionOverwrite(), discord.PermissionOverwrite()
        if private:
            everyone.view_channel, crew.view_channel = False, True
        if cat_spec.get("owner_only"):  # nobody gets an allow: only the owner (and admins) can see it
            everyone.view_channel = False
        if spec.get("readonly") or spec.get("crew_only"):
            everyone.send_messages = False
        if spec.get("crew_only"):
            crew.send_messages = True
        for target, want in ((self.guild.default_role, everyone), (self.roles["crew"], crew)):
            if ch.overwrites_for(target) != want:
                await ch.set_permissions(target, overwrite=None if want.is_empty() else want, reason=REASON)

    # ------------------------------------------------------------ server-wide settings

    async def server_settings(self):
        g, changes = self.guild, {}
        icon = (ASSETS / "icon.png").read_bytes()
        if g.icon is None or self.state.get("icon_sha") != sha(icon):
            changes["icon"] = icon
        afk, system = self.chans.get(L.AFK_CHANNEL), self.chans.get(L.SYSTEM_CHANNEL)
        if afk and (g.afk_channel is None or g.afk_channel.id != afk.id or g.afk_timeout != AFK_TIMEOUT):
            changes.update(afk_channel=afk, afk_timeout=AFK_TIMEOUT)
        if system and (g.system_channel is None or g.system_channel.id != system.id):
            changes["system_channel"] = system
        # safety: verified-email accounts only, and Discord scans every image/file for explicit content
        if g.verification_level < discord.VerificationLevel.medium:
            changes["verification_level"] = discord.VerificationLevel.medium
        if g.explicit_content_filter != discord.ContentFilter.all_members:
            changes["explicit_content_filter"] = discord.ContentFilter.all_members
        if changes:
            await g.edit(**changes, reason=REASON)
            say("🏠", f"server settings: {', '.join(changes)}")
        self.state["icon_sha"] = sha(icon)

        # only the owner can create invite links or ping @everyone, so a hijacked account or bot
        # can't let strangers in or spam pings
        everyone = g.default_role
        if everyone.permissions.create_instant_invite or everyone.permissions.mention_everyone:
            perms = discord.Permissions(everyone.permissions.value)
            perms.create_instant_invite = perms.mention_everyone = False
            await everyone.edit(permissions=perms, reason=REASON)
            say("🔐", "only the server owner can create invites and ping @everyone now")

    async def assign_member_roles(self):
        owner = await self.guild.fetch_member(self.guild.owner_id)
        await self.give(owner, *[self.roles[k] for k in L.OWNER_ROLES])
        friend_roles = " + ".join(self.roles[k].name for k in L.FRIEND_ROLES)
        try:
            raw = await self.client.http.get_members(self.guild.id, 1000, None)
        except discord.HTTPException:
            self.note(f"give your friend their roles by hand (see 🎭┃role-guide): {friend_roles}")
            return
        humans = [m for m in raw if not m["user"].get("bot") and int(m["user"]["id"]) != owner.id]
        if len(humans) == 1:  # exactly one other person: that's the friend
            await self.give(await self.guild.fetch_member(int(humans[0]["user"]["id"])),
                            *[self.roles[k] for k in L.FRIEND_ROLES])

    async def give(self, member, *roles):
        missing = [r for r in roles if r and r not in member.roles]
        if missing:
            await member.add_roles(*missing, reason=REASON)
            say("🎀", f"gave {member.display_name}: {', '.join(r.name for r in missing)}")

    # ------------------------------------------------------------ Cat Courier webhooks

    async def ensure_webhooks(self):
        """One 'Cat Courier' webhook per feed channel. It can only post into that one channel."""
        hooks, avatar, created = {}, (ASSETS / "icon.png").read_bytes(), False
        new_look = self.state.get("webhook_avatar_sha") != sha(avatar)
        for key, ch in self.chans.items():
            spec, _ = self.specs[key]
            if not spec.get("courier"):
                continue
            hook = next((w for w in await ch.webhooks() if w.name == L.COURIER_NAME and w.token), None)
            if hook is None:
                hook = await ch.create_webhook(name=L.COURIER_NAME, avatar=avatar, reason=REASON)
                created = True
                say("🪝", f"created a Cat Courier webhook in {spec['name']}")
            elif new_look:
                await hook.edit(avatar=avatar, reason=REASON)  # same link, new picture
                say("🖼️ ", f"new Cat Courier picture in {spec['name']}")
            hooks[spec["courier"]] = hook.url
        self.state["webhook_avatar_sha"] = sha(avatar)
        if created:  # only then does GitHub need the new links; otherwise keep secrets off the disk
            WEBHOOKS_FILE.write_text(json.dumps(hooks, indent=1), encoding="utf-8")
            say("🔑", f"new webhooks: links saved to {WEBHOOKS_FILE.name}. Load them into GitHub "
                      f"(tools\\github_set_webhooks_secret.py), then delete the file")

    # ------------------------------------------------------------ pinned guides

    def emoji(self, name):
        e = self.emojis.get(name)
        return str(e) if e else L.EMOJI_FALLBACK.get(name, "🐾")

    def fmt(self, text):
        text = re.sub(r"\{#(\w+)\}", lambda m: self.chans[m[1]].mention if m[1] in self.chans else f"#{m[1]}", text)
        text = re.sub(r"\{@(\w+)\}", lambda m: self.roles[m[1]].mention if m[1] in self.roles else f"@{m[1]}", text)
        return re.sub(r"\{e:(\w+)\}", lambda m: self.emoji(m[1]), text)

    def render(self, post, colour, how=None):
        e = discord.Embed(title=self.fmt(post["title"]), description=self.fmt(post.get("desc", "")) or None, colour=colour)
        if how:
            e.add_field(name="▶️ How to use it", value=self.fmt(how), inline=False)
        for name, value in post.get("fields", []):
            e.add_field(name=self.fmt(name), value=self.fmt(value), inline=False)
        if post.get("emoji_showcase"):
            names = list(L.EMOJI_FALLBACK)
            third = -(-len(names) // 3)
            for i in range(3):
                chunk = names[i * third:(i + 1) * third]
                e.add_field(name="​", value="\n".join(f"{self.emoji(n)} `:{n}:`" for n in chunk), inline=True)
            e.add_field(name="Stickers", inline=False, value=" · ".join(f"**{s[0]}**" for s in STICKERS.values())
                        + "\nFind them in the sticker picker (the 🙂 button → Stickers).")
        files = []
        if post.get("thumb"):
            files.append((ASSETS / "emojis" / f"{post['thumb']}.png", f"{post['thumb']}.png"))
            e.set_thumbnail(url=f"attachment://{post['thumb']}.png")
        if post.get("image"):
            files.append((ASSETS / post["image"], post["image"]))
            e.set_image(url=f"attachment://{post['image']}")
        e.set_footer(text=L.FOOTER)
        return e, files

    async def post_guides(self):
        done = self.state.setdefault("posts", {})
        for key, ch in self.chans.items():
            spec, cat_spec = self.specs[key]
            posts = await self.handbook_posts() if spec.get("handbook") else spec.get("posts")
            if not posts:
                continue
            rendered = [self.render(p, cat_spec["color"], L.HOW.get(key) if i == 0 else None)
                        for i, p in enumerate(posts)]
            digest = sha(json.dumps([e.to_dict() for e, _ in rendered] + [spec.get("starters", [])],
                                    sort_keys=True, default=str).encode())
            prev = done.get(key, {})
            if prev.get("hash") == digest and await self.still_there(ch, prev.get("id")):
                continue
            if isinstance(ch, discord.ForumChannel):
                first_id = await self.post_forum(ch, spec, rendered, prev.get("id"), cat_spec["color"])
            else:
                first_id = await self.post_messages(ch, posts, rendered)
            done[key] = {"hash": digest, "id": first_id}
            self.save()
            say("📌", f"posted guide in {spec['name']}")

    async def still_there(self, ch, msg_id):
        if not msg_id:
            return False
        try:
            if isinstance(ch, discord.ForumChannel):
                await self.guild.fetch_channel(msg_id)
            else:
                await ch.fetch_message(msg_id)
            return True
        except discord.HTTPException:
            return False

    @staticmethod
    def files(file_specs):
        return [discord.File(path, filename=name) for path, name in file_specs]

    async def post_messages(self, ch, posts, rendered):
        me_id = self.client.user.id
        try:
            await ch.purge(limit=200, check=lambda m: m.author.id == me_id, reason=REASON)
        except (discord.HTTPException, AttributeError):
            pass
        first = None
        for i, (embed, file_specs) in enumerate(rendered):
            msg = await ch.send(embed=embed, files=self.files(file_specs))
            first = first or msg
            if posts[i].get("pin", i == 0) and not isinstance(ch, discord.VoiceChannel):  # voice chats can't pin
                try:
                    await msg.pin(reason=REASON)
                except discord.HTTPException as e:
                    self.note(f"couldn't pin in {ch.name} ({e.text})")
        async for m in ch.history(limit=25):  # hide the "Meow Butler pinned a message" notices
            if m.type == discord.MessageType.pins_add and m.author.id == me_id:
                await m.delete()
        return first.id

    async def post_forum(self, forum, spec, rendered, old_thread_id, colour):
        if old_thread_id:
            try:
                await (await self.guild.fetch_channel(old_thread_id)).delete(reason=REASON)
            except discord.HTTPException:
                pass
        embed, file_specs = rendered[0]
        made = await forum.create_thread(name=embed.title[:100], embed=embed, files=self.files(file_specs), reason=REASON)
        try:
            await made.thread.edit(pinned=True, reason=REASON)
        except discord.HTTPException as e:
            self.note(f"couldn't pin the guide post in {spec['name']} ({e.text})")
        started = self.state.setdefault("starters", [])
        for st in spec.get("starters", []):
            if st["name"] in started:
                continue
            tags = [t for t in forum.available_tags if t.name in st.get("tags", [])]
            await forum.create_thread(name=st["name"], applied_tags=tags, reason=REASON,
                                      embed=discord.Embed(description=self.fmt(st["desc"]), colour=colour))
            started.append(st["name"])
        return made.thread.id

    # ------------------------------------------------------------ owner handbook (read live from the server)

    def sees(self, ch, role=None):
        """Can someone holding only `role` (plus @everyone) see this channel?"""
        everyone = self.guild.default_role
        base = discord.Permissions(everyone.permissions.value | (role.permissions.value if role else 0))
        if base.administrator:
            return True
        view = base.view_channel
        for target in (everyone, role):
            if target is not None and ch.overwrites_for(target).view_channel is not None:
                view = ch.overwrites_for(target).view_channel
        return view

    def about(self, ch, spec):
        text = (spec.get("topic") or (spec.get("posts") or [{}])[0].get("desc", "")) if spec else (getattr(ch, "topic", "") or "")
        text = re.split(r"(?<=[.!?])\s", re.sub(r"\{[#@]\w+\}|\{e:\w+\}", "", text).strip(), maxsplit=1)[0]
        return text if len(text) <= 70 else text[:69].rsplit(" ", 1)[0] + "…"

    async def handbook_posts(self):
        g, me_id = self.guild, self.client.user.id
        roles = sorted(await g.fetch_roles(), reverse=True)
        chans = {c.id: c for c in await g.fetch_channels()}
        crew = next(r for r in roles if r.id == self.roles["crew"].id)
        bot_roles = [r for r in roles if r.is_bot_managed()]
        role_key = {r.id: k for k, r in self.roles.items()}
        spec_by_id = {self.chans[k].id: s for k, (s, _) in self.specs.items()}
        rooms = lambda role: [c.mention for c in sorted(chans.values(), key=lambda c: (c.position, c.id))
                              if not isinstance(c, discord.CategoryChannel) and self.sees(c, role)]
        posts = [dict(title="👑 The Owner Handbook", thumb="meow_cool", pin=True, desc=(
            "**Only you can see this channel.** It's the full manual of the server: every channel, role, permission, "
            "bot and automation. The builder rewrites it from the live server every time it runs, so it stays accurate.\n\n"
            "**Inside (scroll down):**\n1️⃣ Your to-do list\n2️⃣ Every channel: what it's for and who can see it\n"
            "3️⃣ Roles top to bottom, with their exact powers\n4️⃣ Bots and their limits\n"
            "5️⃣ The Cat Courier (feeds + paper search)\n6️⃣ Security settings\n"
            "7️⃣ Emojis, stickers & server settings\n8️⃣ How to change things, and what to do in an emergency")),
            dict(title="1️⃣ Your to-do list", thumb="paw", desc=(
                f"☐ **Reset Meow Butler's key** and don't copy it: [Developer Portal → Bot → Reset Token]"
                f"(https://discord.com/developers/applications/{me_id}/bot)\n"
                "☐ **When your friend joins**, give them ☁️ Grey Meow · 🛡️ Guardian Cat · 🐾 Meow Crew · the pings\n"
                "☐ **Cat Bot:** type `/setup` in {#catch}\n"
                "☐ **Hide bot commands elsewhere** (optional): Server Settings → **Integrations** → each bot → "
                "**Channels** → turn off *All Channels* → add only its own channel\n"
                "☐ **Pin** the Cat Courier welcome message in {#radar}\n"
                "☐ **2FA** for you and your friend: User Settings → My Account → Enable Authenticator App\n"
                "☐ **Never kick Meow Butler**: it owns the Cat Courier's webhooks"))]

        cats = sorted((c for c in chans.values() if isinstance(c, discord.CategoryChannel)), key=lambda c: (c.position, c.id))
        kids = lambda cid: sorted((c for c in chans.values() if not isinstance(c, discord.CategoryChannel) and c.category_id == cid),
                                  key=lambda c: (isinstance(c, (discord.VoiceChannel, discord.StageChannel)), c.position, c.id))
        fields = []
        for cat in [None] + cats:
            lines = []
            for c in kids(cat.id if cat else None):
                who = "🔓 everyone" if self.sees(c) else "🔒 Meow Crew" if self.sees(c, crew) else "👑 only you"
                bots = [r.name for r in bot_roles if r.tags.bot_id != me_id and self.sees(c, r)]
                about = self.about(c, spec_by_id.get(c.id))
                lines.append(f"{c.mention} · {who}" + (f" · 🤖 {', '.join(bots)}" if bots else "") + (f"\n{about}" if about else ""))
            if lines:
                fields.append((cat.name if cat else "No category", "\n".join(lines)))
        posts += chunk_posts("2️⃣ Every channel", "🔓 everyone · 🔒 Meow Crew only · 👑 only you · 🤖 bots that can see it",
                             fields, "yarn", pin=True)

        fields = []
        for r in roles:
            if r.is_default():
                continue
            if r.is_bot_managed():
                who = ("The builder bot. Owns the Cat Courier webhooks. **Never kick it.**" if r.tags.bot_id == me_id
                       else f"Discord's automatic role for the {r.name} bot.")
            else:
                who = L.ROLE_HELP.get(role_key.get(r.id), "Made by hand, not by the builder.")
            powers = ["**Administrator: can do everything**"] if r.permissions.administrator else perm_names(r.permissions)
            facts = [f"color #{r.colour.value:06X}" if r.colour.value else "no color",
                     "shown separately in the member list" if r.hoist else "", "anyone can @mention it" if r.mentionable else ""]
            fields.append((r.name, f"{who}\n**Extra powers:** {', '.join(powers) or 'none (cosmetic)'}\n"
                                   f"*{' · '.join(f for f in facts if f)}*"))
        fields.append(("@everyone (every member has these)", ", ".join(perm_names(g.default_role.permissions))))
        posts += chunk_posts("3️⃣ Roles, top to bottom", "Higher roles win when roles disagree. What a role can *see* also "
                             "depends on each channel's settings (see 2️⃣).", fields, "meow_cool", pin=True)

        fields = []
        for r in bot_roles:
            if r.tags.bot_id == me_id:
                fields.append((f"🎩 {r.name} (the builder)",
                               "Administrator. Built this server and owns the 7 Cat Courier webhooks. Its key is reset "
                               "after every use, so nobody can control it. **Never kick it**: Discord would delete the "
                               "webhooks and the feeds would stop."))
                continue
            cfg = self.match_bot(r)
            risky = [p for p in RISKY if getattr(r.permissions, p)]
            fields.append((f"🤖 {r.name}", (cfg["about"] + "\n" if cfg and cfg.get("about") else "")
                           + f"**Can see:** {' '.join(rooms(r)) or 'nothing'}\n**Risky powers:** {', '.join(risky) or 'none ✅'}"
                           + (f"\n[Invite link]({cfg['invite']})" if cfg else "")))
        fields.append(("➕ Adding a new bot", "1. Invite it from its official site and **untick Administrator**\n"
                       "2. At first it sees every public room. Keep it in {#botplay}: on each channel it shouldn't see, "
                       "⚙️ → **Permissions** → add the bot's role → ❌ View Channel. Or re-run the builder, "
                       "which locks it everywhere."))
        posts += chunk_posts("4️⃣ Bots and their limits", "Every bot lives in its own room and can't see the rest of the house.",
                             fields, "meow_sus")

        feeds = json.loads((HERE / "cat-courier" / "feeds.json").read_text(encoding="utf-8"))["feeds"]
        where = {s["courier"]: self.chans[k].mention for k, (s, _) in self.specs.items() if s.get("courier")}
        by_channel = {}
        for f in feeds:
            by_channel.setdefault(f["channel"], []).append(f["name"])
        fields = [("How it works", "A small program in your private GitHub repo **cat-courier** runs every hour on "
                   "GitHub's free servers. It reads the feeds below and posts new items through webhooks owned by "
                   "Meow Butler. Webhooks can only post: they can't read or change anything. Their links live only in "
                   "GitHub's encrypted secret `DISCORD_WEBHOOKS`."),
                  ("🔎 The form", f"[Open the Cat Courier form]({L.COURIER_FORM}) → **Run workflow** → *search papers* · "
                   "*follow keywords* · *unfollow keywords* · *list my keywords* · *check feeds now*. "
                   "Results go to {#radar}.")]
        fields += [(f"Feeds → {where.get(ck, ck)}", ", ".join(names_)) for ck, names_ in by_channel.items()]
        fields += [("➕ Add or remove a feed", f"[Edit feeds.json]({L.COURIER_REPO}/edit/main/feeds.json) → copy a line → "
                    "change `name`, `url` and `channel` → **Commit changes**. YouTube url: "
                    "`https://www.youtube.com/feeds/videos.xml?channel_id=ID`"),
                   ("🎯 arXiv keywords", "Same file, the arXiv line's `keywords` list. Keywords you *follow* are added "
                    "to it automatically."),
                   ("🩺 If something breaks", f"[Actions tab]({L.COURIER_REPO}/actions): click a red ❌ run → the "
                    "**Deliver** step says what failed. Feeds stopped completely? Check Meow Butler is still here.")]
        posts += chunk_posts("5️⃣ The Cat Courier", "", fields, "meow_shock")

        ev = g.default_role.permissions
        fields = [("New members", f"Verification: **{g.verification_level.name}** (verified email needed) · "
                   f"image scanning: **{g.explicit_content_filter.name.replace('_', ' ')}**"),
                  ("Invites & @everyone", f"Invite links: **{'everyone' if ev.create_instant_invite else 'only you and Guardian Cats'}** · "
                   f"@everyone pings: **{'everyone' if ev.mention_everyone else 'only you and Guardian Cats'}**"),
                  ("2FA for moderators", f"**{'Required' if g.mfa_level.value else 'Not required yet'}**. To require it: "
                   "Server Settings → **Safety Setup** → *Require 2FA for moderator actions* (needs 2FA on your account)."),
                  ("Bots", "No third-party bot has admin or moderation powers, and each one sees only its own room "
                   "(see 4️⃣). Meow Butler's key is reset after every use."),
                  ("Secrets", "Bot key: only in `.env` while the builder runs, then deleted. Webhook links: only in "
                   "GitHub's encrypted secret. The GitHub repo is private."),
                  ("Audit log", "Server Settings → **Audit Log** shows who changed what, and when.")]
        posts += chunk_posts("6️⃣ Security settings", "", fields, "meow_angry")

        stickers = await g.fetch_stickers()
        fields = [("Custom emojis", " ".join(f"{e}" for e in g.emojis) or "none"),
                  ("Stickers", ", ".join(s.name for s in stickers) or "none"),
                  ("Art", "The icon (two best-buddy cats bumping paws), welcome banner, emojis and stickers were drawn by the builder "
                   "(the `assets` folder)."),
                  ("Calls", f"Idle for {g.afk_timeout // 60} min → moved to "
                   f"{g.afk_channel.mention if g.afk_channel else 'nowhere'}"),
                  ("System messages", f"\"Someone joined\" messages go to {g.system_channel.mention if g.system_channel else 'nowhere'}"),
                  ("Boosts", f"Boost level **{g.premium_tier}**. Level 1: more emoji slots & an invite background · "
                   "level 2: server banner & role icons · level 3: custom invite link.")]
        posts += chunk_posts("7️⃣ Emojis, stickers & server settings", "", fields, "meow_stars")

        fields = [("🎭 Give or remove a role", "Right-click the person → **Roles** → tick/untick. Phone: tap their name → "
                   "**Manage** → **Roles**."),
                  ("➕ Add a channel", "Click **+** next to a category. Inside a 🔒 category it stays Meow-Crew-only "
                   "automatically. Change it later: hover → ⚙️."),
                  ("✏️ Rename or reorder", "Hover a channel → ⚙️ to rename. Drag channels and categories to reorder. "
                   "Roles: Server Settings → **Roles** (drag to reorder)."),
                  ("🧹 Delete messages", "Hover a message → ••• → **Delete Message** (you can delete anyone's)."),
                  ("🛠️ Big changes", "Edit `layout.py` in the *Discord Server Builder* folder. "
                   "You'll reset Meow Butler's key and paste it into `.env`; run `build.py`; then reset the key again."),
                  ("🆘 Something looks hacked", "1. Reset Meow Butler's key (Developer Portal → Bot → **Reset Token**)\n"
                   "2. Server Settings → **Integrations** → remove any bot or webhook you don't recognise\n"
                   "3. Change your Discord password and check 2FA is on\n"
                   "4. Server Settings → **Audit Log** to see what happened\n"
                   f"5. To stop the courier: [GitHub → Secrets]({L.COURIER_REPO}/settings/secrets/actions) → delete `DISCORD_WEBHOOKS`")]
        posts += chunk_posts("8️⃣ How to change things", "", fields, "paw")
        return posts

    # ------------------------------------------------------------ third-party bots

    @staticmethod
    def match_bot(role):
        for cfg in L.BOTS:
            if role.tags.bot_id in cfg["ids"] or any(m in role.name.lower() for m in cfg["match"]):
                return cfg
        return None

    async def lock_bots(self):
        my_id = self.client.user.id
        found = set()
        channels = {c.id: c for c in self.guild.channels}
        channels.update({c.id: self.guild.get_channel(c.id) or c for c in self.chans.values()})
        for role in [r for r in self.guild.roles if r.is_bot_managed() and r.tags.bot_id != my_id]:
            cfg = self.match_bot(role)
            keys = cfg["channels"] if cfg else L.DEFAULT_BOT_CHANNELS
            allowed = {self.chans[k].id for k in keys if k in self.chans}
            if cfg:
                found.add(cfg["name"])

            safe = discord.Permissions(role.permissions.value & SAFE_BOT_PERMS.value)
            if safe.value != role.permissions.value:
                try:
                    await role.edit(permissions=safe, reason=REASON)
                    say("✂️ ", f"{role.name}: removed admin/moderation powers")
                except discord.HTTPException:
                    self.note(f"couldn't trim {role.name}'s powers: in Server Settings → Roles, drag "
                              f"'{L.BOT_NAME}' above '{role.name}', then run build.py again")
            extra = cfg.get("extra", {}) if cfg else {}
            for ch in channels.values():
                if isinstance(ch, discord.CategoryChannel) or ch.id not in allowed:
                    want = KEEP_OUT
                elif isinstance(ch, (discord.VoiceChannel, discord.StageChannel)):
                    want = discord.PermissionOverwrite(**{**VOICE_ROOM, **extra})
                else:
                    want = discord.PermissionOverwrite(**{**TEXT_ROOM, **extra})
                if ch.overwrites_for(role) != want:
                    await ch.set_permissions(role, overwrite=want, reason=REASON)
            try:
                member = await self.guild.fetch_member(role.tags.bot_id)
                await self.give(member, self.roles["bots"])
            except discord.HTTPException:
                pass
            rooms = ", ".join(channels[i].name for i in allowed if i in channels)
            say("🔒", f"{role.name} can only see: {rooms}")
        return [b for b in L.BOTS if b["name"] not in found]

    # ------------------------------------------------------------ report

    def summary(self, missing):
        g = self.guild
        print()
        say("✅", f"'{g.name}' is built: {len(self.chans)} channels, {len(self.roles)} roles, {len(self.emojis)} emojis")
        if missing:
            say("🤖", "bots not invited yet (invite them, then run build.py again to lock them in their rooms):")
            for b in missing:
                print(f"     - {b['name']}: {b['invite']}")
        for n in self.notes:
            say("⚠️ ", n)


async def check(client, guild):
    say("🔍", f"{guild.name} (id {guild.id}), boost tier {guild.premium_tier}, "
              f"emoji slots {len(guild.emojis)}/{guild.emoji_limit}, sticker slots {guild.sticker_limit}")
    say("🛡️ ", f"bot is admin: {guild.me.guild_permissions.administrator}")
    for cat, chans in guild.by_category():
        print(f"   [{cat.name if cat else 'no category'}]")
        for c in chans:
            print(f"      {type(c).__name__:<14} {c.name}")
    print("   roles:", ", ".join(r.name for r in reversed(guild.roles)))
    bots = [r.name for r in guild.roles if r.is_bot_managed() and r.tags.bot_id != client.user.id]
    print("   other bots:", ", ".join(bots) or "none")


RISKY = ["administrator", "manage_guild", "manage_roles", "manage_channels", "kick_members", "ban_members",
         "moderate_members", "manage_webhooks", "manage_messages", "manage_threads", "manage_nicknames",
         "manage_expressions", "manage_events", "view_audit_log", "mention_everyone", "create_instant_invite"]


async def audit(client, guild):
    """Shows every bot's roles and what it can actually do, channel by channel."""
    roles = {r.id: r for r in await guild.fetch_roles()}
    for role in sorted(roles.values(), reverse=True):
        if role.is_bot_managed() and role.tags.bot_id != client.user.id:
            m = await guild.fetch_member(role.tags.bot_id)
            print(f"\n🤖 {m.name}")
            print("   roles:", ", ".join(f"{r.name}" for r in reversed(m.roles)))
            for r in m.roles:
                bad = [p for p in RISKY if getattr(r.permissions, p)]
                print(f"      {r.name:<16} powers: {', '.join(bad) or 'nothing risky'}")
            base = m.guild_permissions
            print("   server-wide risky powers:", ", ".join(p for p in RISKY if getattr(base, p)) or "none")
            for ch in guild.channels:
                if isinstance(ch, discord.CategoryChannel):
                    continue
                p = ch.permissions_for(m)
                if p.view_channel:
                    bad = [x for x in RISKY if getattr(p, x)]
                    print(f"   👁️  {ch.name:<28} send={p.send_messages}  risky: {', '.join(bad) or 'none'}")
    print()
    for r in sorted(roles.values(), reverse=True):
        if not r.managed:
            bad = [p for p in RISKY if getattr(r.permissions, p)]
            print(f"🎭 {r.name:<18} {', '.join(bad) or 'nothing risky'}")
    everyone = guild.default_role
    for label, role in (("guest (no roles)", None), ("🐾 Meow Crew", discord.utils.get(guild.roles, name="🐾 Meow Crew"))):
        seen = []
        for ch in guild.channels:
            if isinstance(ch, discord.CategoryChannel):
                continue
            ow_all, ow_role = ch.overwrites_for(everyone), ch.overwrites_for(role) if role else None
            view = everyone.permissions.view_channel
            if ow_all.view_channel is not None:
                view = ow_all.view_channel
            if ow_role and ow_role.view_channel is not None:
                view = ow_role.view_channel
            if view:
                seen.append(ch.name)
        print(f"\n👀 a {label} sees {len(seen)} channels: {', '.join(seen)}")


def pick_guild(client):
    wanted = os.getenv("GUILD_ID")
    if wanted:
        return client.get_guild(int(wanted))
    named = [g for g in client.guilds if norm(g.name).replace(" ", "") == "meow&meow"]
    if len(named) == 1:
        return named[0]
    return client.guilds[0] if len(client.guilds) == 1 else None


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    load_dotenv(HERE / ".env")
    token = (os.getenv("DISCORD_TOKEN") or "").strip()
    if not token:
        sys.exit("Put your bot token in .env first (DISCORD_TOKEN=...)")
    client = discord.Client(intents=discord.Intents.default())
    result = {"code": 0}

    @client.event
    async def on_ready():
        try:
            guild = pick_guild(client)
            if guild is None:
                say("❓", f"the bot is in {len(client.guilds)} servers; invite it to yours with:")
                print(f"   https://discord.com/oauth2/authorize?client_id={client.user.id}&permissions=8&integration_type=0&scope=bot")
                if client.guilds:
                    print("   or set GUILD_ID in .env to one of:", ", ".join(f"{g.name} ({g.id})" for g in client.guilds))
                result["code"] = 2
            elif "--check" in sys.argv:
                await check(client, guild)
            elif "--audit" in sys.argv:
                await audit(client, guild)
            else:
                await Builder(client, guild).run()
        except Exception:
            traceback.print_exc()
            result["code"] = 1
        finally:
            await client.close()

    client.run(token, log_level=logging.WARNING)
    sys.exit(result["code"])


if __name__ == "__main__":
    main()
