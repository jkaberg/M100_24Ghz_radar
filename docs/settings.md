# Settings

## Values

| Name | |
|---|---|
| `occupancy` | Presence, on every change |
| `presence_state` | `none` / `presence` / `move`, at most every 10 s. The S_2 has no `move` |
| `illuminance` | At most every 60 s, and only on a real change |
| `target_distance` | Distance to the target in m, only when distance reporting is on |
| `safe_mode` | `true` = started without the radar code, see [Troubleshooting](troubleshooting.md) |

## Distance

Distance reporting is off by default. Set `distance_report_interval` to turn it on.

| Name | |
|---|---|
| `distance_report_interval` | 0 = off (default), otherwise 1-3600 s: at most one distance report per interval. Repeated values are never sent |
| `distance_deadband` | Only report distance after it moved this many cm. 0 = every change, 10-20 skips the radar's ±10 cm jitter |
| `distance_offset` | Calibration in cm, added to every reading (-300 to 300). Stand at a known distance and adjust until it matches |
| `distance_scale` | Calibration in %, applied before the offset (50 to 200). Only needed if the error grows with distance |

## Radar

`move_sensitivity`, `presence_sensitivity`, `detection_distance_min`, `detection_distance_max` and
`presence_timeout` work as on the stock firmware. The limits differ between the models, see
[Devices](devices.md#differences-between-the-models).

- The 24GV2 and 24GV3 radars round the ranges to 0.75 m steps.
- The radar chip forgets the sensitivities when it restarts, after a power cut and on the 24GV2
  and 24GV3 also every 3 days or so. The firmware writes the last known values back within a
  minute.
- A sensitivity of `0` that stays means none is known yet: set it once.
