# Devices

Go by the manufacturer name on the device page in Zigbee2MQTT or ZHA. Most of these are `TS0601`, and
the name on the box says little about the hardware inside.

| Model | Manufacturer | Status |
|---|---|---|
| ZY-M100-24GV2 | `_TZE204_7gclukjs` | Supported from v1.0.3 |
| ZY-M100-24GV3 | `_TZE204_ya4ft0w4` | Supported from v1.0.4 |
| ZY-M100-24GV3 | `_TZE200_ya4ft0w4` | Not supported, different Zigbee module |
| ZY-M100-24GV3 | `_TZE204_gkfbdvyx`, `_TZE200_gkfbdvyx` | Not supported, different radar firmware |
| ZY-M100-S_2 | `_TZE204_qasjif9e` | Supported from v1.0.6 |
| ZY-M100-S_2 | `_TZE200_qasjif9e`, `_TZE204_ztqnh5cg`, `_TZE204_iadro9bf`, `_TZE284_iadro9bf` | Not tested, not offered the update |
| ZY-M100-S_1 | `_TZE204_e5m9c5hl` | Added, not tested on hardware yet ([#8](https://github.com/jkaberg/zy-m100-firmware/issues/8)) |
| ZY-M100-S_1 | `_TZE204_sxm7l9xa` | Not tested, not offered the update. Same datapoints as `_TZE204_e5m9c5hl` in Zigbee2MQTT, so it may follow #8 |
| ZY-M100-L | `_TZE204_ztc6ggyl` | Not supported, the Zigbee module isn't confirmed |
| ZG-204ZM | `_TZE200_2aaelwxk` | Not supported, a different sensor |

All supported models show up as `ZY-M100-ZRD` after the update (`ZY-M100-24GV2-ZRD` with the v1.0.6 converter and older).

## What was tested

| | 24GV2 | 24GV3 | S_2 |
|---|---|---|---|
| Sensors confirmed | 3 | 3 | 3 |
| Update from stock over the air | yes | yes | yes |
| Presence and illuminance | yes | yes | yes |
| Changing settings | yes | yes | yes |
| Distance reports | not recorded | yes | not reported |
| Power cut | yes | not reported | yes |
| Longest run reported | not recorded | 75 h | 25 days |

The full results are in [Verification](verification.md#on-hardware), and the reports in
[#1](https://github.com/jkaberg/zy-m100-firmware/issues/1) (24GV3) and
[#4](https://github.com/jkaberg/zy-m100-firmware/issues/4) (S_2).

## Differences between the models

| | 24GV2 | 24GV3 | S_2 |
|---|---|---|---|
| Radar | 24 GHz | 24 GHz | 5.8 GHz |
| `presence_state` | `none`, `presence`, `move` | `none`, `presence`, `move` | `none`, `presence` |
| Sensitivity | move and presence, up to 10 | move and presence, up to 10 | `move_sensitivity` only, up to 9 |
| Longest `presence_timeout` | 1500 s | 15000 s | 1500 s |

On the S_2, writes to `presence_sensitivity` are accepted but do nothing, and the stock
`detection_delay` setting isn't exposed yet.

One S_2 left the network once, on the first reboot after the update. Permit join got it back,
and it hasn't been seen since ([#5](https://github.com/jkaberg/zy-m100-firmware/issues/5)).

## Why a variant has to be added by hand

The firmware needs the same Zigbee module (ZT3L) and has to know which datapoints the radar chip
uses. An image on the wrong module can leave you with wired recovery only, so every variant is
confirmed on a real sensor before it's offered the update.
