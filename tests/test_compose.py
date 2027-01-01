import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="module")
def config():
    docker = shutil.which("docker")
    if docker is None:
        pytest.skip("docker is not installed")
    output = subprocess.check_output(  # noqa: S603
        [docker, "compose", "config", "--format", "json"], cwd=ROOT
    )
    return json.loads(output)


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


def test_key_management_has_no_network():
    docker = shutil.which("docker")
    if docker is None:
        pytest.skip("docker is not installed")
    output = subprocess.check_output(  # noqa: S603
        [docker, "compose", "--profile", "tools", "config", "--format", "json"], cwd=ROOT
    )
    assert json.loads(output)["services"]["keys"]["network_mode"] == "none"
