from datetime import date, datetime
from decimal import Decimal
from typing import override

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import VivosunThermoConfigEntry
from .const import DEVICE_SENSOR_TYPES, DEVICE_TYPES, DOMAIN, PROBE_TYPES, SENSOR_TYPES
from .coordinator import ProbeData, VivosunThermoSensorCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: VivosunThermoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data

    probe_sensors = [
        VivosunThermoSensor(coordinator, probe_type, description)
        for description in SENSOR_TYPES
        for probe_type in PROBE_TYPES
        if coordinator.data.get(probe_type) is not None
    ]
    device_sensors = [
        VivosunThermoDeviceSensor(coordinator, description)
        for description in DEVICE_SENSOR_TYPES
        if coordinator.data.get(description.key) is not None
    ]
    async_add_entities([*probe_sensors, *device_sensors])


def _device_info(coordinator: VivosunThermoSensorCoordinator) -> DeviceInfo:
    device_type = DEVICE_TYPES.get(coordinator.discovery_name, {})
    return DeviceInfo(
        identifiers={(DOMAIN, coordinator.discovery_address)},
        name=coordinator.name,
        manufacturer=device_type.get("manufacturer"),
        model=device_type.get("model"),
    )


class VivosunThermoSensor(CoordinatorEntity[VivosunThermoSensorCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        coordinator: VivosunThermoSensorCoordinator,
        probe_type: str,
        description: SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)

        self.entity_description = description
        self.probe_type = probe_type
        self.sensor_type = description.key

        self._attr_name = f"{probe_type.capitalize()} {description.name}"
        self._attr_unique_id = (
            f"{coordinator.discovery_name}-{coordinator.discovery_address}"
            f"-{probe_type}-{description.key}"
        )
        self._attr_device_info = _device_info(coordinator)

    def _probe_data(self) -> ProbeData | None:
        return self.coordinator.data.get(self.probe_type)

    @property
    @override
    def native_value(self) -> StateType | date | datetime | Decimal:
        probe_data = self._probe_data()
        return probe_data[self.sensor_type] if probe_data is not None else None

    @property
    @override
    def available(self) -> bool:
        return super().available and self._probe_data() is not None


class VivosunThermoDeviceSensor(CoordinatorEntity[VivosunThermoSensorCoordinator], SensorEntity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        coordinator: VivosunThermoSensorCoordinator,
        description: SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)

        self.entity_description = description
        self._attr_unique_id = (
            f"{coordinator.discovery_name}-{coordinator.discovery_address}-{description.key}"
        )
        self._attr_device_info = _device_info(coordinator)

    @property
    @override
    def native_value(self) -> StateType | date | datetime | Decimal:
        return self.coordinator.data.get(self.entity_description.key)

    @property
    @override
    def available(self) -> bool:
        return super().available and self.native_value is not None
