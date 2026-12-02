# Proposal: weekly thermostat schedules in official Tuya

We seek maintainer feedback on exposing weekly schedules for two privately tested BEOK/Tuya thermostat product IDs: `if6pqia2gbtvqa6l` and `wb5zvenpm04lf9xd`.

The seven daily RAW datapoints share a 25-byte format: one day byte followed by six hour/minute/unsigned-big-endian-temperature records. Temperatures use tenths of a degree Celsius. The [README](README.md) records the exact DP mapping; this package provides a pure codec and synthetic tests for review.

## Proposed ownership

1. **`tuya-device-handlers`:** review the codec, product-specific RAW mappings, and any necessary quirks. Restrict initial support to the two examined product IDs. Keep encoding and decoding independent of Home Assistant state and network access. Expand coverage only with evidence for additional products.
2. **Home Assistant Core / Tuya:** agree on a structured representation and supported actions for retrieving schedules and, once the official transport is verified, updating a period or copying a day. Use the existing integration's authentication and transport. Device-specific bounds, concurrency checks, permissions, and confirmation belong in the integration layer rather than a generic byte codec.
3. **Dashboard presentation:** keep the custom schedule card separate. Core support should remain usable by automations and other clients without that card.

The official integration already documents [`tuya.get_feeder_meal_plan` and `tuya.set_feeder_meal_plan`](https://www.home-assistant.io/integrations/tuya/#list-of-actions). These provide a precedent for structured schedule actions, not proof that thermostat writes use the same supported transport.

## Evidence and remaining work

Private tests confirmed reception of real schedule reports through official Tuya MQTT after the prototype supplied the missing RAW mappings, including updates after changes. Private editing tests succeeded on both products; multi-day copying was tested on one product. These operations used an alternative cloud route through an existing LocalTuya client. These results establish device-side payload behavior; they do not verify schedule writes through the official SDK.

The [prototype screenshots](README.md#prototype-screenshots) show the **BEOK BOT-W506-WIFI** (`if6pqia2gbtvqa6l`) only. They are real, user-authorized views of the weekly programme and a copy dialog with Monday and Tuesday selected. The dialog was cancelled without saving or sending changes; the image documents its preparation rather than an executed copy.

The examined data models mark the schedule fields read/write. That declaration alone does not establish that the official SDK exposes a working write path. Before proposing write actions, verify that path on both products and document its supported payload type, failure behavior, and reported-state confirmation.

Mode control (`auto`, `home`, `temporary`) needs separate transport validation. The prototype's standard route rejected manual and temporary commands; its alternative cloud route succeeded. This codec does not implement mode control, and no numeric error code is claimed for those observed rejections.

An eventual implementation should preserve untouched periods, reject stale expected schedules, check current device limits, and distinguish command acceptance from confirmation. A copy affecting several days should report individual outcomes and avoid automatic retries after uncertain writes. Displayed schedules should continue to reflect reported data.

## Suggested sequence

- Obtain agreement on the codec, mappings, and repository boundaries.
- Add reviewed handler coverage and investigate any official-SDK gaps.
- Propose Core read support, then verified write actions with focused tests.
- Develop dashboard editing independently against the agreed interface.

This is an experimental proposal in [TheElmz/beok-tuya-schedule](https://github.com/TheElmz/beok-tuya-schedule), not an installable integration or an already submitted issue or pull request. ChatGPT generated the code and technical documentation from user requirements and device context. The repository owner does not claim authorship as a programmer, technical maintenance or code review. Independent human technical review remains pending; see [Authorship and technical review](README.md#authorship-and-technical-review). Submission must follow the [Open Home Foundation AI policy](https://contributors.home-assistant.io/start/ai-policy/). Test fixtures remain synthetic; the linked prototype screenshots are real and shared with the user's authorization. Private raw diagnostic dumps are not included.
