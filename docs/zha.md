# Install with ZHA

On Zigbee2MQTT? See [Install with Zigbee2MQTT](install.md).

The firmware works on ZHA too. ZHA reads the same update index as Zigbee2MQTT, and a quirk adds
the settings and the distance. It's confirmed by one user on a 24GV2 (`_TZE204_7gclukjs`) and a
24GV3 (`_TZE204_ya4ft0w4`), see [#7](https://github.com/jkaberg/zy-m100-firmware/issues/7). The
S_2 hasn't been tested on ZHA.

You need the sensor paired and working in ZHA, close to the coordinator or a router and on stable
power.

Note that there's no way back to the stock firmware without opening the sensor and flashing it
with a wire.

## Install

1. Put [`zy_m100_zrd.py`](https://raw.githubusercontent.com/jkaberg/zy-m100-firmware/main/zha/zy_m100_zrd.py)
   in `/config/custom_zha_quirks/`. Create the folder if you don't have it.
2. Add the quirks folder and the update index to Home Assistant's `configuration.yaml`, then
   restart Home Assistant. If you already have a `zha:` section, merge this into it.

   ```yaml
   zha:
     custom_quirks_path: /config/custom_zha_quirks
     zigpy_config:
       ota:
         extra_providers:
           - type: z2m
             url: https://github.com/jkaberg/zy-m100-firmware/releases/latest/download/z2m_ota_index.json
   ```

3. Check the manufacturer name on the device page against the [supported devices](devices.md),
   then select Update there. It takes 10-20 minutes. Don't cut the power during the update, or for
   a minute afterwards.
4. ZHA may show an error when it finishes, eg. `The update could not be started`, and offer the
   update again. The update can have gone through anyway, so go to the next step before you retry.
5. Remove the sensor from ZHA, restart Home Assistant and add a device. The sensor should show up
   by itself as `ZY-M100-ZRD_1` by `Radar-ZRD`, whichever model you have. If it doesn't, press the
   button on the sensor.

Check your automations and dashboards afterwards, entity names can change.

## Settings

They work as described in [Settings](settings.md), with these differences:

- `Target distance` stays empty until `Distance report interval` is above 0.
- Distance calibration (`distance_offset`, `distance_scale`) and `safe_mode` aren't in the quirk.

## The settings are missing

- Restart Home Assistant after adding the quirk, Reconfigure alone isn't enough.
- The device page should say `ZY-M100-ZRD_1` by `Radar-ZRD`. If it shows the stock model, remove
  the sensor and add it again.
- A quirk for the stock sensor doesn't work after the update, even with the model name changed. It
  uses Tuya datapoints, which this firmware doesn't have. Keep it if you have other sensors on
  stock.

## Later updates

New releases show up as an update on the device page. If the quirk has changed, replace the file
and restart Home Assistant.
