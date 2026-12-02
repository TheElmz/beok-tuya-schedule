# BEOK weekly schedules: official Tuya integration proposal

[Leer en español](README_ES.md)

This is a preparatory contribution package for Home Assistant's **official Tuya integration**. It contains documentation, a standalone Python codec, and synthetic tests. It is not an installable Home Assistant integration, and no upstream pull request has been submitted.

## Verified scope

Two BEOK/Tuya thermostat product profiles have been examined privately:

| Identified device | Tuya product ID |
| --- | --- |
| **BEOK BOT-W506-WIFI** | `if6pqia2gbtvqa6l` |
| Second BEOK thermostat; exact commercial model not yet confirmed | `wb5zvenpm04lf9xd` |

The second profile is not identified as BOT-W506-WIFI. These findings do not establish compatibility with the rest of the BEOK range.

Schedule reports were received through the official integration's Tuya MQTT connection after the prototype added the missing RAW datapoint mappings. Editing was verified privately on both products, and multi-day copying on one product, using an alternative cloud route through an existing LocalTuya client. **Writing schedules through the official Tuya SDK has not been verified.** Successful writes through the prototype do not establish that capability.

The codec examples and test fixtures use synthetic schedules. The two screenshots below are real views of the BOT-W506-WIFI prototype, shared with the user's authorization. Private raw diagnostic dumps are not included.

## Prototype screenshots

### Weekly programme

![BEOK BOT-W506-WIFI weekly programme in Home Assistant](https://github.com/user-attachments/assets/b5cfe332-6e23-4184-8fba-f1fa4fba7c1d)

Real, user-authorized screenshot of the **BEOK BOT-W506-WIFI** prototype (`if6pqia2gbtvqa6l`). The dashboard card is separate from the proposed backend. The prototype uses an auxiliary cloud route for writes; schedule writes through the official Tuya SDK remain unverified.

### Copy dialog

![BEOK BOT-W506-WIFI copy dialog with Monday and Tuesday selected](https://github.com/user-attachments/assets/a148b3bb-17b8-4f7e-a074-49f728e6c787)

Copy dialog from the same BOT-W506-WIFI prototype, with **Monday and Tuesday** selected. It was cancelled without saving or sending changes; this screenshot shows the preparation of a copy, not a completed operation.

## Observed format

Each day uses `week_program_13_N`, where `N` is Monday `1` through Sunday `7`:

| Day | DP ID |
| --- | --- |
| 1 | 104 |
| 2 | 107 |
| 3 | 108 |
| 4 | 110 |
| 5 | 111 |
| 6 | 112 |
| 7 | 113 |

A base64 RAW value decodes to **25 bytes**:

- One byte identifies the day, from `1` to `7`.
- Six four-byte periods follow: hour, minute, then an unsigned 16-bit big-endian temperature in tenths of a degree Celsius.

These observations apply to the two listed product IDs. Other products and firmware variants require separate evidence.

## Codec and tests

`beok_codec.py` provides `decode_day` and `encode_day(day, periods, product_id=...)`. Validation covers the payload format and numerical representability. It does **not** guarantee that a temperature is permitted by a thermostat's current limits or firmware.

Run the synthetic tests from this package directory:

```sh
python -m unittest discover -s tests -v
```

See [UPSTREAM_PROPOSAL.md](UPSTREAM_PROPOSAL.md) for the proposed division between device handlers and Home Assistant Core. A dashboard card remains a separate concern.

## Project status

Published at [TheElmz/beok-tuya-schedule](https://github.com/TheElmz/beok-tuya-schedule). This is an experimental reference project for technical review, not a release-ready integration. No upstream issue or pull request has been submitted.

## Authorship and technical review

The repository owner supplied the requirements, device context, interface examples and feedback that guided the prototype. The owner is sharing the results as a thermostat user and does not claim to be the programmer, technical maintainer or code reviewer.

ChatGPT generated the reference code, tests and technical documentation, and executed the documented checks with the available tools. No independent review by a human programmer has been completed. Passing the synthetic tests does not establish that the code is ready for an official integration.

The project is shared so others can examine and build on the findings. Independent human technical review, adaptation to the official Tuya transport, and an identified technical maintainer remain pending. Any upstream contribution must follow the [Open Home Foundation AI policy](https://contributors.home-assistant.io/start/ai-policy/), including human review and understanding before submission.
