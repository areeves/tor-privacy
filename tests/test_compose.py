from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="module")
def config():
    return yaml.safe_load((ROOT / "docker-compose.yml").read_text())


def test_no_published_ports(config):
    assert not any(service.get("ports") for service in config["services"].values())


def test_app_has_no_route_out(config):
    assert list(config["services"]["app"]["networks"]) == ["backend"]
    assert config["networks"]["backend"]["internal"] is True


def test_torrc_targets_the_app_address(config):
    app = config["services"]["app"]
    address = app["networks"]["backend"]["ipv4_address"]
    target = f"HiddenServicePort 80 {address}:{app['environment']['SERVICE_PORT']}"
    assert target in (ROOT / "tor" / "torrc.example").read_text().splitlines()


def test_tool_containers_have_no_network(config):
    for name in ("keys", "test"):
        assert config["services"][name]["network_mode"] == "none"
