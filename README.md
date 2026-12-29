# ZY-M100 quiet firmware

[![Release](https://img.shields.io/github/v/release/jkaberg/zy-m100-firmware?sort=semver)](https://github.com/jkaberg/zy-m100-firmware/releases/latest)
[![Zigbee2MQTT 2.x](https://img.shields.io/badge/Zigbee2MQTT-2.x-FFC135)](https://www.zigbee2mqtt.io/)
[![Installs over the air](https://img.shields.io/badge/install-over%20the%20air-2ea44f)](#install)
[![License](https://img.shields.io/github/license/jkaberg/zy-m100-firmware)](LICENSE)
[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/jkaberg)

Tuya ZY-M100 presence sensors flood your Zigbee network. They send the distance to the target about once a second, all the time, and a few of them can keep the whole network busy.

This firmware stops that. It installs over the air from Zigbee2MQTT or ZHA, so there's no soldering, no opening the sensor and no Tuya hub.

| Measured on | Stock | This firmware |
|---|---|---|
| ZY-M100-24GV2 | 35-120 messages a minute | 4 messages in 3 minutes |
| ZY-M100-S_2, empty room | about 73 000 messages a day | 12 messages an hour |

## What it does

- Only real changes are sent, never a repeated value.
- Presence is still reported the moment it changes.
- Distance is off by default. Turn it on with your own interval, from 1 second to 1 hour.
- Distance can be calibrated, with an offset and a scale stored on the sensor.
- Sensitivity settings are restored when the radar forgets them, eg. after a power cut.
- New releases show up as an update in Zigbee2MQTT and ZHA.

## Supported devices

Check the manufacturer on the device page in Zigbee2MQTT or ZHA, not the name on the box. The same name is used for different hardware, "WZ-M100-W" is atleast three different sensors.

| Model | Manufacturer | Status |
|---|---|---|
| ZY-M100-24GV2 | `_TZE204_7gclukjs` | Confirmed working |
| ZY-M100-24GV3 | `_TZE204_ya4ft0w4` | Confirmed working, on three sensors |
| ZY-M100-S_2 | `_TZE204_qasjif9e` | Confirmed working, on three sensors. Needs v1.0.6 or newer |
| ZY-M100-S_1 | `_TZE204_e5m9c5hl` | Being worked on ([#8](https://github.com/jkaberg/zy-m100-firmware/issues/8)) |

Anything else is not supported, and the update isn't offered to it. [Devices](docs/devices.md) has what was tested on each model, the differences between them and the variants that don't work.

## Install

You need the sensor paired and working, on stable power and close to the coordinator or a router. Then follow the guide for your setup:

- [Zigbee2MQTT](docs/install.md), 2.x
- [ZHA](docs/zha.md), works but is less tested

Note that there's no way back to the stock firmware without opening the sensor and flashing it with a wire.

If something goes wrong, see [Troubleshooting](docs/troubleshooting.md).

## Documentation

- [Devices](docs/devices.md): what's tested, and how the models differ
- [Install with Zigbee2MQTT](docs/install.md): also offline install and later updates
- [Install with ZHA](docs/zha.md): also the quirk and what's different on ZHA
- [Settings](docs/settings.md): every value and setting explained
- [Troubleshooting](docs/troubleshooting.md): failed updates, safe mode and re-pairing
- [How it works](docs/how-it-works.md): firmware design, recovery and build
- [Findings](docs/findings.md): why the sensor floods, and why the radar chip can't be fixed over the air
- [Verification](docs/verification.md): test results and remaining risk
- Radar chip protocol, [V2](docs/gd32-7gclukjs-protocol.md) and [V3](docs/gd32-ya4ft0w4-protocol.md)
- [Red-team reports](docs/redteam/)

## Building from source

See [Build](docs/how-it-works.md#build).

## Help and feedback

Open an [issue](https://github.com/jkaberg/zy-m100-firmware/issues). Include the manufacturer name, the firmware version and the Zigbee2MQTT or Home Assistant log. If you have a variant that isn't on the list and want to help test, open one aswell.

## Credits

This builds directly on other people's work:

- [slacky1965/tuya_thermostat_zrd](https://github.com/slacky1965/tuya_thermostat_zrd): the firmware structure, build system and OTA packaging this started from
- [romasku/tuya-zigbee-switch](https://github.com/romasku/tuya-zigbee-switch): the first-boot handoff, and the proof that stock Tuya modules take custom firmware over the air
- [Telink Zigbee SDK](https://github.com/telink-semi/telink_zigbee_sdk)
- [Andrik45719/ZY-M100](https://github.com/Andrik45719/ZY-M100): the radar chip dumps and the first analysis of its update path
- [andi-at-1/z2m-tuya-mcu-ota](https://github.com/andi-at-1/z2m-tuya-mcu-ota): the Tuya MCU-OTA protocol work
- [pvvx](https://github.com/pvvx): TlsrPgm for wired recovery, and ZigbeeTLc
- adiov, tandarra, kkossev and everyone in [Koenkk/zigbee2mqtt#19045](https://github.com/Koenkk/zigbee2mqtt/issues/19045) who took these sensors apart and documented what they found
- [Zigbee2MQTT](https://github.com/Koenkk/zigbee2mqtt) and zigbee-herdsman
- Everyone who tested on their own sensors and reported back in the issues

## License

Apache-2.0, see [LICENSE](LICENSE). `firmware/src/ota_scheme/` contains MIT-licensed code from romasku/tuya-zigbee-switch, see [NOTICE](NOTICE).
