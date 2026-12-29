"""ZHA quirk for the converted ZY-M100 (Radar-ZRD / ZY-M100-ZRD_1)."""

from zigpy.quirks import CustomCluster
from zigpy.quirks.v2 import QuirkBuilder, ReportingConfig
from zigpy.quirks.v2.homeassistant import (
    EntityPlatform,
    EntityType,
    UnitOfLength,
    UnitOfTime,
)
import zigpy.types as t
from zigpy.zcl.clusters.measurement import OccupancySensing
from zigpy.zcl.foundation import BaseAttributeDefs, ZCLAttributeDef


class PresenceState(t.enum8):
    none = 0
    presence = 1
    move = 2


class RadarCluster(CustomCluster, OccupancySensing):
    class AttributeDefs(OccupancySensing.AttributeDefs):
        presence_state = ZCLAttributeDef(id=0xF000, type=PresenceState)
        target_distance = ZCLAttributeDef(id=0xF001, type=t.uint16_t)
        distance_report_interval = ZCLAttributeDef(id=0xF002, type=t.uint16_t)
        distance_deadband = ZCLAttributeDef(id=0xF003, type=t.uint16_t)
        move_sensitivity = ZCLAttributeDef(id=0xF004, type=t.uint8_t)
        presence_sensitivity = ZCLAttributeDef(id=0xF005, type=t.uint8_t)
        detection_distance_min = ZCLAttributeDef(id=0xF006, type=t.uint16_t)
        detection_distance_max = ZCLAttributeDef(id=0xF007, type=t.uint16_t)
        presence_timeout = ZCLAttributeDef(id=0xF008, type=t.uint16_t)


C = OccupancySensing.cluster_id


def number(q, name, label, lo, hi, step=1, **kw):
    return q.number(
        name, C, min_value=lo, max_value=hi, step=step,
        translation_key=name, fallback_name=label, **kw,
    )


q = QuirkBuilder("Radar-ZRD", "ZY-M100-ZRD_1").replaces(RadarCluster)
q = q.enum(
    "presence_state", PresenceState, C,
    entity_platform=EntityPlatform.SENSOR, entity_type=EntityType.STANDARD,
    translation_key="presence_state", fallback_name="Presence state",
    reporting_config=ReportingConfig(min_interval=10, max_interval=3600, reportable_change=1),
)
q = q.sensor(
    "target_distance", C, multiplier=0.01, unit=UnitOfLength.METERS,
    translation_key="target_distance", fallback_name="Target distance",
)
q = number(q, "move_sensitivity", "Move sensitivity", 0, 10)
q = number(q, "presence_sensitivity", "Presence sensitivity", 0, 10)
q = number(q, "detection_distance_min", "Detection distance min", 0, 10, 0.75,
           multiplier=0.01, unit=UnitOfLength.METERS)
q = number(q, "detection_distance_max", "Detection distance max", 0.75, 10, 0.75,
           multiplier=0.01, unit=UnitOfLength.METERS)
q = number(q, "presence_timeout", "Presence timeout", 1, 15000, unit=UnitOfTime.SECONDS)
q = number(q, "distance_report_interval", "Distance report interval", 0, 3600,
           unit=UnitOfTime.SECONDS)
q = number(q, "distance_deadband", "Distance deadband", 0, 500, unit=UnitOfLength.CENTIMETERS)
q.add_to_registry()
