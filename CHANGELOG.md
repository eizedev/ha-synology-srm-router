# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- **Breaking:** requires Home Assistant 2026.11.0 or newer (before: 2026.10.3). Home
  Assistant's package for testing integrations starts with that version, and only tested versions
  are supported. Update Home Assistant before you update the integration.

## [0.6.0] - 2026-12-18

### Added

- Mesh points of a mesh router: a connection sensor (with uplink, band and signal) and a client
  count for each, and the tracker attribute `mesh_point`, which says which node a client uses
  and is kept when a single read of the mesh points fails.
  They appear on their own after the next update; routers and access points without mesh points
  get none.
  [#93](https://github.com/eizedev/ha-synology-srm-router/pull/93), [#98](https://github.com/eizedev/ha-synology-srm-router/pull/98), thanks @GeorgeWright.

## [0.5.3] - 2026-12-15

### Fixed

- Signing in again after a certificate change: when SRM's auto block refuses the login once the
  new certificate is trusted, the dialog now asks for the account again. Before, it showed the
  certificate again, and each *Trust* only extended the block.
  [#86](https://github.com/eizedev/ha-synology-srm-router/issues/86), [#88](https://github.com/eizedev/ha-synology-srm-router/pull/88), thanks @bartolije.
- Reconfigure: when the stored account fails on the changed connection, for example after a
  password change or because of SRM's auto block, the dialog now asks for the account. Before,
  each confirmation repeated the failed login until SRM's auto block blocked Home Assistant. If
  the certificate changes while you enter the account, the dialog shows the new one to confirm.
  [#85](https://github.com/eizedev/ha-synology-srm-router/issues/85), [#89](https://github.com/eizedev/ha-synology-srm-router/pull/89), thanks @bartolije; [#91](https://github.com/eizedev/ha-synology-srm-router/pull/91).

## [0.5.2] - 2026-12-13

### Fixed

- Signing in again after a certificate change: when the account is wrong once the new certificate
  is trusted, the dialog asks for the account again instead of showing the certificate, whose
  *Trust* button repeated the same failed login until SRM's auto block blocked Home Assistant
  ([#84](https://github.com/eizedev/ha-synology-srm-router/pull/84), thanks @bartolije).

## [0.5.1] - 2026-11-02

### Changed

- The integration is in the HACS default list: the README and the installation page say to search
  for it in HACS instead of adding a custom repository.
  [#38](https://github.com/eizedev/ha-synology-srm-router/issues/38)

## [0.5.0] - 2026-10-31

### Added

- Repairs for router settings that weaken a router, each with a page in the docs that says what to
  change in SRM: access to SRM allowed from the internet, the auto block switched off, a firewall
  default policy that allows traffic from the internet. Checked with the slow update; a repair
  goes once the setting is safe. Read only, as everything else.
  [#35](https://github.com/eizedev/ha-synology-srm-router/issues/35)
- Discovery: routers and access points that announce themselves on the network (mDNS) are offered
  in Home Assistant with host and HTTPS port filled in; a Synology NAS announcing itself the same
  way is left out, and a device already set up keeps its host.
  [#36](https://github.com/eizedev/ha-synology-srm-router/issues/36)

## [0.4.0] - 2026-10-30

### Added

- An *IPv6 prefix* sensor on routers: the prefix the provider delegated to the LAN, with the prefix
  of every local network as an attribute.
- A *Router events* entity on routers: it fires when the IPv6 prefix of a local network changes and
  when the firewall changes (rules added, removed, switched, moved, or a default policy changed),
  once per read with everything that changed. The last state is stored, so a change made while
  Home Assistant was off fires after its start. A blueprint sends notifications.
  [#34](https://github.com/eizedev/ha-synology-srm-router/issues/34)

## [0.3.0] - 2026-10-30

### Added

- Ethernet ports per device: a link sensor (connectivity) and the link speed (Mbit/s, diagnostic)
  for every port, WAN and LAN 1, 2, ..., read with the fast update. In a mesh only the device's own
  ports. [#32](https://github.com/eizedev/ha-synology-srm-router/issues/32)

- A *New clients* event entity per device: it fires when a client is online for the first time,
  with its name, addresses, connection and band, and whether its MAC address is a private (random)
  one. A client counts as new once; clients present at the first start, or appearing while a
  device's lists are missing, are taken in without an event. A blueprint sends notifications and
  leaves out private addresses unless you include them.
  [#31](https://github.com/eizedev/ha-synology-srm-router/issues/31)

## [0.2.1] - 2026-10-30

### Added

- A *Wi-Fi events* entity per device: it fires when a radio set to a fixed channel runs on
  another one (on 5 GHz usually a radar switch) and when a Wi-Fi network is switched off or on,
  once per network. A radio on automatic channel selection changing its channel is no event. A
  blueprint sends notifications for them.
  [#54](https://github.com/eizedev/ha-synology-srm-router/issues/54)

## [0.2.0] - 2026-10-30

### Added

- Wi-Fi per device: the channel of each radio (with the channel set in SRM), the allowed channel
  width as a diagnostic, transmit power and Wi-Fi mode (disabled by default), and a binary sensor
  per Wi-Fi network and band that says whether it is on, for every network SRM has (primary,
  guest, ...). With Smart Connect on, its switch decides for all bands. The Wi-Fi passwords that
  SRM sends along never reach Home Assistant (aiosynologysrm 0.10.0 keeps only known fields).
  [#33](https://github.com/eizedev/ha-synology-srm-router/issues/33)

### Fixed

- Old trackers can be deleted in Home Assistant. With *Track all clients*, a tracker of a client
  that no longer matters is no longer provided at setup, unless you chose its client or changed the
  tracker or its device (name, area, label, icon, category, alias, hidden, used by a person). Home
  Assistant then shows it as unavailable and offers *Delete*; until now it said away and could not
  be deleted. It comes back with the same entity ID when its client does.
  [#14](https://github.com/eizedev/ha-synology-srm-router/issues/14),
  [#45](https://github.com/eizedev/ha-synology-srm-router/issues/45)
- A client device left without its tracker is removed at the next setup. Devices of other
  integrations for the same client stay.

### Changed

- Automations, templates and dashboards that read such an old tracker see `unavailable` instead of
  `not_home`.

## [0.1.3] - 2026-10-30

### Fixed

- No more warning from Home Assistant about `DeviceEntry.config_entries` when a tracker names its
  device; that access stops working in Home Assistant 2027.10.

### Changed

- Every tracker is the main entity of a device of its own, which carries the client's name from
  SRM and its MAC address, as Home Assistant 2026.11 expects; it warned that trackers without
  device info stop working in 2028.11. On Home Assistant 2026.10 this adds a device for each
  tracked client; until now only clients another integration knows had one. Entity IDs stay; a
  name you gave a tracker's device stays too. [#47](https://github.com/eizedev/ha-synology-srm-router/issues/47)
- When a single read fails while the others work (the values it feeds show as unknown), the log
  says so once at info level, naming the read and the device, and again when it works. Before, only
  the debug log showed it.

## [0.1.2] - 2026-10-26

### Fixed

- A tracker's device keeps the client's name from SRM. When another integration knows the same
  MAC address (a Sonos speaker, a vacuum), Home Assistant renamed it to the host name the client
  reports on every load, and the tracker showed as `<host name> <name>`. Names you gave in Home
  Assistant stay. [#30](https://github.com/eizedev/ha-synology-srm-router/issues/30)

### Changed

- Release notes show the zip's SHA-256 in a block of its own, readable on phones.
- Docs: which entity IDs differ when Home Assistant runs in German, for the example dashboard; a
  roadmap in the README.

## [0.1.1] - 2026-10-26

### Fixed

- The icon is readable on light themes: transparent, with a variant for dark themes.
- Smaller screenshots in the README, side by side.

## [0.1.0] - 2026-10-26

### Added

- First version: one device per Synology router or access point (SRM), configured in the UI with
  certificate pinning, reauthentication and reconfiguration. Without a checked certificate the
  account step warns before the password is entered; adding a pinned device again keeps its pin.
  A certificate from a public authority (for example Let's Encrypt) is checked against the
  authorities and a name the user gives (the host name, or a name entered for a device added by
  its IP address; never a name read from the certificate), so its renewals need no
  confirmation; SRM's own certificate is pinned, and pinning stays available for the other kind.
  Reauthentication and *Reconfigure* name what was trusted so far and never switch between name
  and pin on their own. A checked device whose name or fingerprint is missing is refused and
  asks to confirm the certificate again, instead of connecting unchecked. *Reconfigure* warns
  before a checked device is switched to an unchecked certificate or to HTTP.
- Sensors for CPU load, memory, download and upload rate, clients (all, per Wi-Fi band and wired)
  and last boot; on routers WAN connection, public IPv4 and IPv6 address, WAN address type and
  whether the router is behind NAT.
- Device trackers that combine the client lists of all routers and access points, with the
  device, connection and radio a client uses; they keep their last reliable location for a while
  when the device a client was on cannot be read. After a restart, trackers of clients SRM no
  longer lists come back as away, with their last name.
- A repair when SRM's auto block locks out Home Assistant, also during setup (at the login or
  the first update), with a new login attempt every 15 minutes; it goes away with the entry.
- On routers: DHCP leases and reservations, the usage of each network's DHCP pool, and the number
  of firewall rules with a hash that changes with every rule change; the lists behind them as
  attributes (who holds an address and whether it is unknown, reservations not seen for 30 days,
  the rule table with hits and duplicates) on sensors that are disabled by default, with Markdown
  card templates that escape names from the devices (line breaks included), and dashboard views. A
  hits sensor per firewall rule on request (option *Sensor per firewall rule*). On every device:
  used and free space per USB volume.
- Diagnostics without addresses, names or secrets; the docs list what is stored and who can see
  it.
- English and German.
- Documentation website at https://ha-synology-srm-router.eize.dev/, with one page per repair
  (linked from the repair) and Markdown card templates for dashboards; screenshots and an example
  dashboard to download; a page of ideas and tested example automations.
- The tracker choice offers the clients that matter first (online, named in SRM, with an IPv4 DHCP
  lease or reservation, or seen in the last 30 days); all known clients on request. "Track all" covers
  exactly those, and new clients as they appear.
- Trackers carry the name given in SRM, also for clients on an access point, and count a client
  as away only after a configurable time (3 minutes by default), also right after a restart of
  Home Assistant. The Wi-Fi signal is left out of the recorded history, so the database does not
  grow with every change of a few dB.
- "Last seen" keeps clients for 30 days and is deleted with the last router or access point.
- Routers of separate networks each keep the trackers of their own clients; an access point keeps
  trackers when no configured router knows its clients, or when chosen in its menu.
- Trackers carry the client's IPv6 address (`ip6_address`, not link-local), and both addresses
  fall back to the router's DHCP leases and reservations: SRM's client list leaves out many
  addresses its own DHCP server handed out.
- Each Home Assistant installation logs in under its own session name, so its sessions can be told
  apart in SRM.

[Unreleased]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.5.3...v0.6.0
[0.5.3]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.5.2...v0.5.3
[0.5.2]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.5.1...v0.5.2
[0.5.1]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.3.0...v0.4.0
[0.3.0]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.2.1...v0.3.0
[0.2.1]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.1.3...v0.2.0
[0.1.3]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/eizedev/ha-synology-srm-router/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/eizedev/ha-synology-srm-router/releases/tag/v0.1.0
