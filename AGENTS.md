# AGENTS.md

Instructions for AI coding agents working on this repository. People should read
[CONTRIBUTING.md](CONTRIBUTING.md) first; this file adds what an agent tends to get wrong.

## What this is

A Home Assistant custom integration (domain `synology_srm_router`) for Synology routers and
access points running SRM. It reads only, through the library
[aiosynologysrm](https://github.com/eizedev/aiosynologysrm); every call to the router goes through
that library.

## Commands

```sh
uv sync                       # environment from uv.lock (Home Assistant and its test harness)
uv run pytest --cov           # coverage must stay at 100 %
uv run ruff check . && uv run ruff format --check .
uv run mypy                   # strict
```

hassfest, the HACS check and the tests on the oldest supported Home Assistant (`hacs.json`,
harness found by `scripts/oldest_ha.py`) run in CI only. README and `docs/installation.md` name
that minimum too; a test keeps them equal.

## Rules that matter here

- **One config entry per SRM device.** Client locations are combined across all entries in
  `coordinator.LocationHub` with `aiosynologysrm.helpers.locate_clients()`. Do not query other
  entries' devices from an entry.
- **Coordinators poll, entities never do.** Fast coordinator: load, clients, Wi-Fi clients, Ethernet ports, mesh points, WAN.
  Slow coordinator: system information, plus the optional reads in `SLOW_READS` (DHCP leases,
  reservations and servers, firewall rules and hits, IPv6 prefixes on routers; USB volumes,
  Wi-Fi settings, status and networks). One failing fast
  read leaves its part empty, and only when every read fails does the update fail; a failing
  optional slow read keeps its last value. The fast coordinator's `has_mesh_points` also keeps
  its last value while the mesh read fails, so `mesh_point` stays on trackers. A failing read
  is logged at info once, and once when it works again (`gather_partial`). Reads the device does
  not offer are skipped, with their entities. Both coordinators share one client, so a
  remembered login error (auto block, credentials) stops both without another login.
- **Events** compare each read with the last one and never fire for the state at startup or after
  a failed read. Router events (`changes.py`) store what they last saw in `.storage`, so a change
  made while Home Assistant was off fires, but only once it has started (`async_at_started`),
  when automations listen.
- **Trackers**: routers own them (access points only without a router), in a fixed order, so the
  load order does not matter. A tracker holds its location for `LOCATION_GRACE` while the device
  it was on is missing. Each tracker provides `device_info` (MAC, name from SRM) and is its
  device's main entity (`has_entity_name`, no name); `device_info` is `@final` in Home Assistant
  2026.10 for type checkers only, hence the `type: ignore`. At setup, a registered tracker is
  provided again only if `hub.wants()` holds or the user changed it (`changed_by_user`); the rest
  stay in the registry, unavailable and deletable. Client devices of the entry with no entity left
  are removed (`async_remove_device`, never the router's or access point's own device).
- **Errors**: authentication, two-factor, missing admin rights and certificate errors raise
  `ConfigEntryAuthFailed` (reauth shows what was trusted before and confirms the new
  certificate: by a name the user enters when a public authority vouches for it, never a name
  taken from the certificate; else by its fingerprint); SRM's auto block raises a repair
  and is retried every `BLOCKED_RETRY`; everything else is `UpdateFailed` or
  `ConfigEntryNotReady`. A failed setup always logs out. Risky router settings
  (`repairs.py`) raise warning repairs; one stays while its setting is unknown and goes only once
  the setting is safe or the entry is removed, so an ignored repair stays ignored. Messages come from `strings.json` (`exceptions`).
- **Texts**: every user-facing text is in `strings.json` and in both `translations/en.json` and
  `translations/de.json`. Do not name SRM menu paths you have not checked on a device.
- **Schemas use `probatio`** (Home Assistant 2026.10), not voluptuous.
- **No personal data** in code, docs or tests. Test data comes from aiosynologysrm's anonymized
  fixtures in `tests/fixtures/`.
- **Docs describe the current state**: update `README.md`, `docs/` and `CHANGELOG.md` (Keep a
  Changelog, under `[Unreleased]`) in the same change. Commit messages follow Conventional
  Commits.
- **`.claude/settings.json`** keeps claude.ai session links out of commits and pull requests
  (`attribution.sessionUrl: false`) and denies reads of secret files. Cloud sessions read only
  this settings file, so keep these keys.
- **Website**: `docs/` and `zensical.toml` are https://ha-synology-srm-router.eize.dev/, built by
  `.github/workflows/docs.yml` with the shared design from eizedev/brand (`docs-site/`);
  `docs/assets/site.css` and the footer `overrides/partials/copyright.html` are copied in at build
  time and not committed. Every repair has a page in
  `docs/repairs/`, linked from the repair with `learn_more_url`; help links in the config flow
  point to sections of `docs/configuration.md` (`DOCS_*` in `config_flow.py`).
- **Screenshots** come from the demo instance in `scripts/demo/` (CONTRIBUTING.md, "Demo instance
  and screenshots"); regenerate them when dialogs or pages change, never take them from a real
  network. The example dashboard lives once, in `docs/assets/example-dashboard.yaml`.

## Don'ts

- Don't contact real devices from tests; use `tests/conftest.py`'s `FakeClient`.
- Don't add write actions (services, switches, buttons that change the router).
- Don't edit `uv.lock` by hand.
