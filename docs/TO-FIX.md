# Known Issues — To Fix
> Identified by code read-through with help of Claude — not yet verified on a running bot.

Issues found during a code read-through, please reproduce and fix.
Ordered roughly by impact.

## High

- [ ] **`!createchat` creates no channels on first run** — `commands/roles.py` (`create_group_chat`)
  `new_category` is looked up before the category is created and never reassigned, so a newly
  created category stays `None` → channels/permissions are skipped and it lands in `unsuccessful`.
  Works only on a second run.
  **Fix:** `new_category = await guild.create_category(name=category_name)`.

- [ ] **Error handler never replies for known errors** — `states/error.py`
  `await ctx.reply(embed=embed)` is inside the `else` branch, so "Command not found" /
  "no permission" / "missing argument" embeds are built but never sent.
  **Fix:** move the reply out of the `else`; only `raise error` for unknown errors.

- [ ] **Wrong group ID stored in DB** — `states/roles.py` (`giveRoleOnReact`)
  `role` is reassigned to the guest role before `self.db.insert_usergroup(member.id, role.id)`,
  so the guest role's ID is saved. Also crashes if the guest role doesn't exist.
  Un-reacting (`removeRoleOnUnReact`) never deletes the row.
  **Fix:** use separate variables (`group_role`, `guest_role`); add a delete on un-react.

- [ ] **Reaction handlers crash with empty/missing `message_id.txt`** — `states/roles.py`, `utils.py`
  `read_message_txt(dict=True)` returns `message_id: None` → `payload.message_id not in None` raises `TypeError`.
  **Fix:** guard `if not list_of_post: return`.

## Medium

- [ ] **Tickets can never be closed** — `states/message.py`
  No close command, and `ticket_id.txt` entries are never removed. If a ticket channel is deleted,
  `discord.utils.get(...)` returns `None` → `.mention` throws → user can never open a new ticket.
  **Fix:** add a `!close` command that deletes the channel and its record; treat a missing channel as a stale record.

- [ ] **`!info` crashes for users without an avatar** — `commands/info.py`
  `user.avatar.url` when `avatar is None` (same bug fixed for tickets in `49ee97e`).
  **Fix:** use `user.display_avatar.url`.

- [ ] **Data lost on container rebuild** — `docker-compose.yml`
  ~~`logs/` not mounted~~ — fixed in `3cac2f0` (`./logs:/usr/src/bot/logs`).
  Still open: `database/bot.sqlite` isn't mounted, so the DB is lost on rebuild. Also,
  bind-mounting `ticket_id.txt` / `message_id.txt` when they don't exist on the host makes
  Docker create *directories* instead of files.
  **Fix:** mount `./database:/usr/src/bot/database`; longer term, keep all state files in one `data/` directory and mount that.

## Low

- [ ] **Empty reaction post when `num_roles` is a multiple of 20** — `commands/roles.py` (`create_roles`)
  `floor(n/20) + 1` → use `math.ceil(n / 20)`.

- [ ] **Hardcoded values** — `commands/roles.py`
  `"TA"` role name in `create_group_chat` (should use `configs["staff_role"]`);
  "Minimum/Maximum number of roles is 3/63" messages should use `configs["min_roles"]`/`["max_roles"]`.

- [ ] **Configs imported statically in decorators** — `commands/*.py`
  `from settings import configs as conf` used in `@has_any_role` / default args (existing TODO).

- [ ] **Duplicate Discord packages** — `requirement.txt`
  Both `discord` and `discord.py` are listed; keep only `discord.py`.

- [ ] **Cog loading via `asyncio.run`** — `core/bot_core.py`
  Each cog's `setup` runs in its own event loop before `bot.run`. Prefer loading in `setup_hook`.

- [ ] **Minor cleanup**
  - `Database.init_schema()` runs twice (constructor + `BotCore`).
  - `.env` loading duplicated in `settings.py` and `constants/constants.py`.
  - Nested same-quote f-strings (`f"{configs["emojis"]}"`) require Python ≥ 3.12 — fine for the Docker image (3.13), but worth noting for local dev.
