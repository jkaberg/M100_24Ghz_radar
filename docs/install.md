# Install details

The short version is in the [README](../README.md#install). This page has the rest.

## Converter from the command line

```sh
curl -L -o <z2m data directory>/external_converters/zy-m100-zrd.mjs \
  https://github.com/jkaberg/zy-m100-firmware/releases/latest/download/zy-m100-zrd.mjs
```

The z2m data directory is the folder with `configuration.yaml`. One file covers the sensor both
before and after the update.

In the frontend you can instead paste the file's contents as a new external converter named
`zy-m100-zrd.mjs`, under Settings > Dev console. The OTA index can also be set there, as `zigbee_ota_override_index_location` in the OTA
section of Settings.

## Offline install

Download `zy-m100-zrd-z2m-<version>.zip` from
[Releases](https://github.com/jkaberg/zy-m100-firmware/releases) and unpack it into the z2m data
directory. It contains the converter, the images and `ota/local_ota_index.json`. Then use:

```yaml
ota:
  zigbee_ota_override_index_location: ota/local_ota_index.json
```

For later updates, unpack a newer zip over the old files and restart z2m.

## What happens during the update

1. z2m sends the image to the sensor, which takes 10-20 minutes. Nothing switches over until the
   whole image is downloaded and checked.
2. On its first boot the firmware moves itself into the chip's own update slots. This takes a few
   seconds and maybe a restart or two, which is safe.
3. The sensor joins again with the same IEEE address, this is why Permit join is needed.
4. z2m re-interviews and reconfigures it by itself.

The log may show a couple of `Failed to configure ... has no input cluster msOccupancySensing`
errors right after it rejoins. That's z2m still using the stock device's cluster list, it goes
away after the re-interview a few seconds later.

## Later updates

New releases show up in z2m as "update available", just select Update. Settings are kept. If
a release notes a converter change, replace `zy-m100-zrd.mjs` the same way as above and restart
z2m.

## Why other devices aren't affected

Every stock Tuya MCU module shares the same OTA IDs, so without a filter other Tuya devices would
be offered an image that breaks them. The index therefore only offers the first image to the exact
manufacturer names of the supported sensors, and each file is pinned by SHA-512. z2m's normal OTA
index is still used for all your other devices.
