# Verification

Everything below was done before the first flash, to make it as safe as possible. Then it was
flashed on a test unit; see [On hardware](#on-hardware).

## Run it yourself

```sh
tools/setup.sh          # toolchain, SDK, dumps, venv (sha256-checked)
firmware/build.sh       # builds the current version, runs verify_image.py and check_elf.py
make -C firmware/tests  # everything below except the long libFuzzer run
make -C firmware/tests libfuzzer
```

## What is checked

| Check | What it proves |
|---|---|
| `tests/test_core.c` | Parser (resync, checksum, oversize, cut-off frames), DP codec, product id, dedup, distance policy (deadband, interval incl. 1 s / 0 cm, wrap-around, −3 = no target), distance calibration (offset, scale, clamps, overflow), setting clamps, lux → ZCL conversion. 261 checks |
| `tests/test_glue.c` | The real `app_radar.c` against SDK stubs and a simulated GD32 built from the RE. Covers pairing, rejoin, a 10 min replay of the recorded flood, distance on and off, Zigbee writes echoed through the MCU's rounding, key hold vs MCU reboot, link loss and recovery, the review regressions (no leave mid-join, joined stays joined, resync), and calibration over Zigbee persisting across a restart. 1962 checks |
| `tools/check_frames_gd32.py` | Every frame the firmware sent in the glue test, fed through the **real GD32 firmware's** receive parser under unicorn. All are accepted with the intended reaction, and no MCU-OTA frame is ever sent |
| `tests/handoff/test_handoff.c`, `test_handoff_rom.c` | The real handoff code against a NOR-flash model seeded with a **real stock ZT3L dump** plus our image. A power cut at every one of 759 flash ops (prefix and bit-level partial programming, garbage after an interrupted erase), a watchdog reset at every op, and every pair of cuts on a smaller image, for both stock layouts. 0 failures, ≤ 4 boots to recover. Control runs: romasku's original code fails the double cut, and a wrong marker order fails a single cut |
| `tests/nv/test_nv_leftovers.c` | The SDK's own `drv_nv.c` on the flash as it looks after conversion (leftover download over the NV area), plus 200 layouts with forged NV headers. Nothing lost, no garbage read as valid, no erase outside NV, no loops |
| `tests/fuzz/fuzz_uart.c` | Hostile UART input and random Zigbee writes through the real glue, under ASan/UBSan. Invariants: no MCU-OTA frame, only well-formed frames, never "not joined" while on a network, leave only after a real key-hold frame. 20k random sessions in the default run; libFuzzer reached 786k runs clean |
| `tools/verify_image.py` (every build) | Telink header, CRC, size. The image fits a slot and the first copy can't overlap itself. No boot byte 0x4B at any address the ROM or the handoff inspects, wherever the image sits (0x0, 0x40000, 0x8000, 0x70000) |
| `tools/check_elf.py` (every build) | ZCL reporting is wired up (`report_handler` → timers → `zcl_reportAttrs`). `main()` and the whole handoff run from RAM code, and the RAM-code block fits the Tuya bootloader's 0x5000-byte copy |
| z2m container checks | Both converters load in z2m 2.14.2 and decode reports with the right units. herdsman's own parser reads both OTA files, and its own `findMatchingOtaImage` offers stage 1 only to `_TZE204_7gclukjs`, then the custom-ID image to the converted device, then nothing |

## Red team

Four independent reviews tried to break the design. Their reports are in [redteam/](redteam/).

| Round | Result | Fixed |
|---|---|---|
| OTA acceptance | No blocker. Found 3 brick paths in the original slacky-style handoff | Switched to the romasku A/B handoff, hardened |
| Hardware | No blocker. ZT3L confirmed, pins confirmed | Voltage-sense pin moved to unbonded PC5, voltage gate off |
| Code review | **Blocker**: ZCL reporting was never driven. 3 medium (leave mid-join, a joined device saying "not joined", leave confirm for a child) and 8 low | All fixed, with tests and build checks |
| Final | No blocker. HIGH: z2m doesn't re-interview a rejoined device | Install guide; safe-mode exit fixed; build guards; steering retries |

## On hardware

Test unit (`_TZE204_7gclukjs`, stock Zigbee module 1.0.10 / MCU 1.0.0), z2m 2.14.2, 2026-10-18:

| Step | Result |
|---|---|
| Stock → v1.0.01 over the air | z2m: "OTA updated from 74 to 268513281". Handoff and rejoin by itself, same IEEE |
| Interview + Reconfigure | Identified as `ZY-M100-ZRD_1` / manufacturer 0x6565 / `v1.0.01`; binds and reporting as designed; `safe_mode` false |
| Values | Occupancy, presence state, illuminance (27–28 lx, same as stock just before), ranges and timeout read from the MCU |
| Traffic | Stock: 35–120 messages/min. Custom: **4 messages in 3 min**: one state report, one unchanged report, `occupancy: false` immediately when the room emptied, `presence_state: none` 10 s later |
| v1.0.01 → v1.0.02 over the air | Custom OTA chain (0x6565/0x5244): "OTA updated from 268513281 to 268578817", ~16 min. Rejoined by itself; settings kept; `safe_mode` false. During the download z2m republishes the device on every block request; that's update traffic, not radar reports |
| Automatic reconfigure | With the converter's definition `version` set, z2m reconfigured the device by itself after a restart: "Successfully configured 'test_mmwave' (definition v1.0.3)". After an OTA, z2m re-interviews by itself, so the first update needs only Update + Permit join |

24GV3 (`ya4ft0w4`), v1.0.4-rc1, first unit, reported by hawaltie in
[issue #1](https://github.com/jkaberg/zy-m100-firmware/issues/1), 2026-11-25:

| Step | Result |
|---|---|
| Stock → v1.0.04 over the air | Reported to have gone well, z2m shows 268709889. Not known yet whether it came through the index, so the stock `imageType` is unconfirmed |
| Values | Occupancy and presence state change as they should, so the product id matched. Illuminance reports (101 and 133 lx, no reference to compare with). `safe_mode` false. Sensitivities read 0 ([expected](gd32-ya4ft0w4-protocol.md)) |
| Traffic | 9 publishes in 8 min in the posted log. `presence_state` follows `occupancy` by 10 s, as on the V2 |
| Distance, setting writes, 72 h MCU restart | Not tested yet |

Second unit, reported by Suschibomber in issue #1, 2026-11-30 (debug log attached there):

| Step | Result |
|---|---|
| Stock → v1.0.04 over the air | Offered by the OTA index: stock `manufacturerCode` 4417 (0x1141), `imageType` 54179 (0xd3a3). 987 s, rejoined by itself as `Radar-ZRD` / `ZY-M100-ZRD_1` / `v1.0.04` |
| Configure | Two `has no input cluster msOccupancySensing` errors while z2m still had the stock cluster list, then a re-interview and "Successfully configured (definition v1.0.3)" without user action |
| Values | Sensitivities read 5/5 right after the update. The GD32 is not reset by the module OTA, so these are most likely values written on the stock firmware [inf]. Range 150–675 cm, timeout 30 s read from the MCU |
| Distance | `distance_report_interval` 5: reports every ~5 s, following the target from 4.2 m to 0.7 m |
| Setting writes | `move_sensitivity` 6, `presence_sensitivity` 6, `presence_timeout` 45: each acked and reported back by the MCU |
| 72 h MCU restart | See below |

72 h run on hawaltie's unit, info log of Nov 27 13:11 to Nov 30 16:29 (75 h, posted in issue #1,
2026-11-30):

| Check | Result |
|---|---|
| Uptime | No gap over 59 min (the hourly max report). The 65534 s reports land every 18 h 12 min (Nov 28 07:20, Nov 29 01:32 and 19:45, Nov 30 13:57), which puts the module start at about Nov 27 13:08 with no reboot after it |
| MCU restart | The 72 h mark was about Nov 30 13:08. The room went empty at 13:08:30 and an extra report with new illuminance came at 13:08:32, which fits the MCU's DP dump after its reset [inf]. Occupancy worked as before for the 3 h after it |
| Values | Ranges 0.75–6.75 m and timeout 30 s unchanged for the whole run, `safe_mode` false. `presence_state` follows `occupancy` by a median of 10 s |
| Traffic | Median 35 publishes an hour, 101 at most, in a busy room |
| Anomaly | One occupancy on/off pair missing out of ~950 changes (Nov 30 08:50, `presence_state` went to `move` with `occupancy` false), at a linkquality jump to 255. Most likely lost on a route change [inf] |

Third unit: montoyra reports one `_TZE204_ya4ft0w4` working on v1.0.4 (issue #1, 2026-11-30).

72 h run on Suschibomber's unit, v1.0.4, reported in issue #1 on 2026-12-03:

| Check | Result |
|---|---|
| Uptime | Online the whole time, occupancy sets and clears as before |
| MCU restart | Happened: both sensitivities read 0 afterwards (6 before) |
| Values | Timeout 30 s, ranges 0.75–5.25 m, distance interval 0 and deadband 25 cm unchanged. The MCU reads ranges and timeout back from the radar, so the radar kept those over the MCU reset |

The 0 is the MCU forgetting a value it never reads back ([§7](gd32-ya4ft0w4-protocol.md)), not
the radar losing it. v1.0.05 keeps the last known sensitivities in NV and writes them back after
every MCU or module boot, once the MCU has the radar config (60 s at the latest), and again when
a later dump still shows 0 (3 tries, then once per 10 min). Host-tested against the simulated MCU
(72 h reset, power cut, module-only restart, no echo, radar dropping the write, lost boot frame,
nothing known, values learned from stock).

v1.0.05 on the 24GV2 test unit, 2026-12-03:

| Step | Result |
|---|---|
| v1.0.04 → v1.0.05 over the air | Local index, ~19 min. Rejoined, reconfigured by itself, `safe_mode` false |
| Setting writes | `move_sensitivity` 6, `presence_sensitivity` 4: both echoed back |
| Power cut (15 s) | Rejoined after it. The MCU dump said presence sensitivity 0 and min range 0, range 0.75 m was back a second later, and the module's restore put presence sensitivity back to 4 about 6 s after the rejoin. A direct read gives 6/4 afterwards |
| Radar over a power cut | Ranges 0.75–3 m and timeout 15 s came back unchanged: the radar keeps its own settings over a power cut |

ZY-M100-S_2 (`qasjif9e`), v1.0.6, one unit, z2m 2.14, 2026-12-03:

| Step | Result |
|---|---|
| Stock → v1.0.06 over the air | Offered by the OTA index on the `qasjif9e` fingerprint. Handoff and rejoin by itself, same IEEE |
| Interview + Reconfigure | Identified as `ZY-M100-ZRD_1` / `v1.0.06`; binds and reporting as designed; `safe_mode` false |
| Values | Occupancy immediate; `presence_state` follows it with its 10 s granularity, `move` never appears (presence is a plain bool; single sensitivity). Illuminance reports. Setting writes acked and reported back by the MCU |
| Traffic | Stock: one full DP report every 1–2 s around the clock, ~73k messages a day with the room empty. Custom: 12 messages an hour idle, at most one per 10 s with someone present |
| Idle traffic, 96 h capture | Every 300 s z2m publishes the state without a single changed value; these are most of the idle traffic. The phase follows the module's start (it moved with the power cut below), so it belongs to the 5 min MCU poll. A report in that exchange is not yet found in the code |
| Power cut (15 s) | Rejoined by itself in under 45 s, same IEEE, `safe_mode` false, occupancy in the first message after it. Ranges 0–2.4 m and timeout 22 s unchanged. No sensitivity 0 on MQTT: the module starts with the attribute at 0 as well, so the 0 in the MCU's first dump is not a change and only the restored 8 is reported |
| Uptime | On the network since the flash, 25 days. In the 96 h capture: no gap over 10 min, never offline, sensitivity 8, timeout 22 s and ranges unchanged throughout |
| 72 h MCU restart | Not seen. The power cut set the MCU's start, and for 40 min around the mark (MQTT captured) the 5 min poll kept its phase and every message read sensitivity 8. So the MCU did not come up with a forgotten sensitivity in that window; whether it restarted at all can't be told over MQTT, and the 72 h timer is only known from the 24GV2 and 24GV3 |

## Residual risk

Before the first flash the estimates were roughly 90–95 % that the stock module installs the
image, 95 % that the handoff completes and 90 % that the device comes back updatable over the air.
All three held on the first unit.

Still open:
- other units may have a different stock flash layout. Every known dump has the same one, but it
  can't be checked without a wire;
- long-term behaviour: days of uptime, coordinator restarts, the radar MCU's own 72 h restart.

If a module never shows up on Zigbee again after an update, recovery needs the SWS wire.
