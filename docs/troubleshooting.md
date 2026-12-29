# Troubleshooting

| What you see | What to do |
|---|---|
| No update is offered | Check that the manufacturer name is [supported](devices.md) in the latest release, and that z2m was restarted after adding the converter and the index |
| Update stalls or fails | Move the sensor closer and retry. Nothing switches over until a download is complete and checked |
| Back on Zigbee but values are missing or wrong | Press Reconfigure on the device page, and Interview if it still shows the stock model. If it persists, open an issue: fixes ship over the air |
| `safe_mode` is `true` | The module restarted 5 times within 30 min of each other, so it now runs Zigbee and OTA only. Install a fixed image, or leave it powered for 30 min and restart it once |
| Sensor left the network | Enable Permit join. If it doesn't come back, re-pair it as below |
| Can't re-pair | Power-cycle it 10 times, each under 2 s, then power-cycle once more. Holding the sensor's key for 6 s also works, if your unit has one |
| Never shows up on Zigbee again | Wired recovery: USB-UART on the ZT3L's SWS pad (pad 17), then `make -C firmware flash`. See [How it works](how-it-works.md#recovery-by-design) |

## Reporting a problem

Open an [issue](https://github.com/jkaberg/M100_24Ghz_radar/issues) with the manufacturer name,
the firmware version, the z2m version and the z2m log from when it happened.
