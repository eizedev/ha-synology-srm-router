"""Mesh points of a mesh router: connection, clients, and which one a tracked client uses."""

from __future__ import annotations

from contextlib import ExitStack
from typing import Any
from unittest.mock import patch

from aiosynologysrm import MeshNode, MeshNodes, NetworkDevices, SrmError, WifiDevices
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest

from custom_components.synology_srm_router.coordinator import FastData
from custom_components.synology_srm_router.mesh import mesh_point_label, mesh_points

from .conftest import ROUTER_HOST, SERIALS, UNSUPPORTED, FakeClient, load, make_entry

ROUTER = SERIALS["router"]
WIRELESS = {
    "node_id": 1,
    "name": "Attic",
    "network_status": "online",
    "is_wireless": True,
    "band": "5G",
    "signalstrength": 71,
    "connected_devices": 4,
}
WIRED = {
    "node_id": 2,
    "name": "Garage",
    "network_status": "offline",
    "is_wireless": False,
    "band": "",
    "signalstrength": -1,
    "connected_devices": 0,
}


def _answer(name: str, value: Any) -> Any:
    async def getter(self: FakeClient) -> Any:
        return value

    getter.__name__ = name  # the coordinator checks reads by name
    return getter


def _mesh(*nodes: dict[str, Any]) -> Any:
    own = load("router", "mesh_nodes")["nodes"]
    return patch.object(
        FakeClient,
        "get_mesh_nodes",
        _answer("get_mesh_nodes", MeshNodes.from_api({"nodes": [*own, *nodes]})),
    )


async def _setup(hass: HomeAssistant, **options: Any) -> None:
    entry = make_entry(**options)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _refresh(hass: HomeAssistant) -> None:
    for entry in hass.config_entries.async_entries("synology_srm_router"):
        if entry.state is ConfigEntryState.LOADED:
            await entry.runtime_data.fast.async_refresh()
    await hass.async_block_till_done()


def _state(hass: HomeAssistant, domain: str, unique_id: str) -> Any:
    entity_id = er.async_get(hass).async_get_entity_id(domain, "synology_srm_router", unique_id)
    assert entity_id is not None, unique_id
    state = hass.states.get(entity_id)
    assert state is not None, entity_id
    return state


def _mesh_entities(hass: HomeAssistant) -> list[str]:
    ids = [e.unique_id for e in er.async_get(hass).entities.values()]
    return [i for i in ids if "_mesh_point_" in i]


def test_the_device_itself_is_not_a_mesh_point() -> None:
    nodes = MeshNodes.from_api({"nodes": [{"node_id": 0}, {"node_id": 3}, {"node_id": -1}, {}]})
    assert set(mesh_points(FastData(mesh=nodes))) == {3}
    assert mesh_points(FastData()) == {}


def test_a_mesh_point_without_a_name() -> None:
    assert mesh_point_label(MeshNode.from_api({"node_id": 3})) == "3"


async def test_mesh_points(hass: HomeAssistant) -> None:
    with _mesh(WIRELESS, WIRED):
        await _setup(hass)
    attic = _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_1_connected")
    assert attic.state == "on"
    assert attic.attributes["friendly_name"].endswith("Mesh point Attic")
    assert attic.attributes["device_class"] == "connectivity"
    assert attic.attributes["uplink"] == "wifi"
    assert attic.attributes["band"] == "5G"
    assert attic.attributes["signal"] == 71
    garage = _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_2_connected")
    assert garage.state == "off"
    assert garage.attributes["uplink"] == "ethernet"
    assert garage.attributes["band"] is None
    assert garage.attributes["signal"] is None
    clients = _state(hass, "sensor", f"{ROUTER}_mesh_point_1_clients")
    assert clients.state == "4"
    assert clients.attributes["friendly_name"].endswith("Mesh point Attic clients")
    assert _state(hass, "sensor", f"{ROUTER}_mesh_point_2_clients").state == "0"


async def test_a_mesh_point_that_says_little(hass: HomeAssistant) -> None:
    with _mesh({"node_id": 1}):
        await _setup(hass)
    state = _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_1_connected")
    assert state.state == "unknown"
    assert "uplink" not in state.attributes


async def test_mesh_points_come_and_go(hass: HomeAssistant) -> None:
    with _mesh(WIRELESS):
        await _setup(hass)
    with _mesh(WIRED):
        await _refresh(hass)
    assert _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_1_connected").state == "unavailable"
    assert _state(hass, "sensor", f"{ROUTER}_mesh_point_1_clients").state == "unavailable"
    assert _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_2_connected").state == "off"


async def test_no_mesh_entities_without_mesh_points(hass: HomeAssistant) -> None:
    await _setup(hass)
    assert not _mesh_entities(hass)


async def test_no_mesh_entities_without_the_read(hass: HomeAssistant) -> None:
    UNSUPPORTED[ROUTER_HOST] = {"get_mesh_nodes"}
    with _mesh(WIRELESS):
        await _setup(hass)
    assert not _mesh_entities(hass)


MAC = "02:00:00:00:00:01"


def _client_on(node_id: int, node_name: str) -> Any:
    """Patch the reads so that one tracked client uses this node."""
    client = {
        "mac": MAC,
        "hostname": "tablet",
        "is_online": True,
        "connection": "wifi",
        "mesh_node_id": node_id,
        "mesh_node_name": node_name,
    }
    devices = NetworkDevices.from_api({"devices": [client]})
    stack = ExitStack()
    stack.enter_context(
        patch.object(FakeClient, "get_network_devices", _answer("get_network_devices", devices))
    )
    stack.enter_context(
        patch.object(FakeClient, "get_wifi_devices", _answer("get_wifi_devices", WifiDevices()))
    )
    return stack


async def _tracker(hass: HomeAssistant, node_id: int, node_name: str) -> Any:
    """Set up a tracker for a client on this node and return its state."""
    with _client_on(node_id, node_name):
        await _setup(hass, tracked=[MAC])
    state = _state(hass, "device_tracker", MAC)
    assert state.state == "home"
    assert state.attributes["connected_to"]
    return state


@pytest.mark.parametrize(("node_id", "name"), [(1, "Attic"), (0, "Router")])
async def test_a_tracker_names_its_mesh_point(hass: HomeAssistant, node_id: int, name: str) -> None:
    with _mesh(WIRELESS):
        state = await _tracker(hass, node_id, name)
    assert state.attributes["mesh_point"] == name


async def test_a_tracker_has_no_mesh_point_without_a_mesh(hass: HomeAssistant) -> None:
    """A standalone router names itself, as node 0, for each of its clients."""
    state = await _tracker(hass, 0, "Router")
    assert "mesh_point" not in state.attributes


async def test_a_tracker_keeps_its_mesh_point_while_the_mesh_read_fails(
    hass: HomeAssistant,
) -> None:
    """One failed mesh read does not take `mesh_point` away; a read without mesh points does."""

    async def fail(self: FakeClient) -> MeshNodes:
        raise SrmError("timeout")

    fail.__name__ = "get_mesh_nodes"
    with _client_on(1, "Attic"):
        with _mesh(WIRELESS):
            await _setup(hass, tracked=[MAC])
        with patch.object(FakeClient, "get_mesh_nodes", fail):
            await _refresh(hass)
        assert _state(hass, "binary_sensor", f"{ROUTER}_mesh_point_1_connected").state == (
            "unavailable"
        )
        assert _state(hass, "device_tracker", MAC).attributes["mesh_point"] == "Attic"
        await _refresh(hass)
    assert "mesh_point" not in _state(hass, "device_tracker", MAC).attributes
