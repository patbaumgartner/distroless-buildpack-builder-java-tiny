"""Validate the Java Tiny builder configuration without Docker."""

import re
import sys
import tomllib

with open(sys.argv[1], "rb") as config:
    builder = tomllib.load(config)

assert builder["description"].strip(), "builder description is empty"
assert builder["build"]["image"], "build image is missing"
assert any(run["image"] for run in builder["run"]["images"]), "run image is missing"
assert re.fullmatch(r"\d+\.\d+\.\d+", builder["lifecycle"]["version"]), "invalid lifecycle version"
targets = builder["targets"]
assert targets and all(target["os"] and target["arch"] for target in targets), "invalid target"

uris = [buildpack["uri"] for buildpack in builder["buildpacks"]]
assert uris and all(uri.startswith("docker://") for uri in uris), "invalid buildpack URI"
packages = {uri.rsplit("/", 1)[-1] for uri in uris}
assert builder["order"], "detection order is missing"
for order in builder["order"]:
    assert order["group"], "empty detection group"
    for buildpack in order["group"]:
        package = f"{buildpack['id'].rsplit('/', 1)[-1]}:{buildpack['version']}"
        assert package in packages, f"no buildpack URI matches {package}"
