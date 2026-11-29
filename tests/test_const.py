"""The lookup tables must agree with the shape the coordinator decodes."""

from custom_components.vivosun_thermo.const import (
    DEVICE_SENSOR_TYPES,
    PROBE_TYPES,
    SENSOR_TYPES,
)
from custom_components.vivosun_thermo.coordinator import ProbeData, SensorData


class TestTablesMatchDecodedShape:
    """Entities are built from the tables but read from the decoded data."""

    def test_sensor_types_cover_probe_readings(self):
        """A description whose key is not decoded would KeyError on every state read."""
        assert {d.key for d in SENSOR_TYPES} == set(ProbeData.__annotations__)

    def test_tables_cover_decoded_data(self):
        """Every decoded key is a probe or a device reading; an unknown one gets dead entities."""
        device_keys = {d.key for d in DEVICE_SENSOR_TYPES}
        assert set(PROBE_TYPES) | device_keys == set(SensorData.__annotations__)
        assert not set(PROBE_TYPES) & device_keys

    def test_sensor_type_keys_are_unique(self):
        """Duplicate keys would build two entities sharing a unique_id."""
        for table in (SENSOR_TYPES, DEVICE_SENSOR_TYPES):
            keys = [d.key for d in table]
            assert len(keys) == len(set(keys))
