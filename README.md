# VIVOSUN Thermo component for Home Assistant

VIVOSUN Thermo component for Home Assistant has these features:

-   Scan for nearby devices and add them into Home Assistant automatically with prompt.
-   Read the current temperature, humidity from your deviceand and compute VPD.
-   Supports both probes - main and external.
-   Reports the battery level, from the device's broadcasts (passive mode only).

## Supported Devices

-   **VS-THB1S**: VIVOSUN AeroLab Hygrometer Thermometer

## Installation

### HACS

[![Open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sormy&repository=vivosun-thermo-hass&category=integration)

This repository is not in the HACS default store, so it is added as a custom
repository. The badge above does steps 1 to 3 in one click.

1. Open **HACS** in Home Assistant.
2. From the three-dot menu, choose **Custom repositories**.
3. Paste `https://github.com/sormy/vivosun-thermo-hass`, set the type to
   **Integration**, and select **Add**.
4. Find **VIVOSUN Thermo** in HACS, download it, and restart Home Assistant.

### Manual

`/config` is the Home Assistant configuration directory. The clone goes to a
temporary directory and is deleted afterwards, so the only thing left under
`custom_components` is the integration itself.

```sh
git clone --depth 1 https://github.com/sormy/vivosun-thermo-hass /tmp/vivosun-thermo-hass
mkdir -p /config/custom_components
rm -rf /config/custom_components/vivosun_thermo
cp -r /tmp/vivosun-thermo-hass/custom_components/vivosun_thermo /config/custom_components/
rm -rf /tmp/vivosun-thermo-hass
ha core restart
```

Append `--branch <version>` to the clone to install a specific release rather
than the default branch.

### Adding the device

1. Navigate to Devices and Services.
2. Enable pairing mode on the device.
3. Home Assistant prompts to add it; proceed with the prompt.

### How readings arrive

The device's options offer two update modes:

- **Passive** (default): each poll uses the latest broadcast Home Assistant has heard, from any
  adapter or ESPHome Bluetooth proxy, without connecting to the device. Use this with ESP32-C6
  proxies: they cannot connect to the device at all (the connection fails with `0x3e`), but they
  hear its broadcasts fine.
- **Active**: each poll connects to the device and asks for the readings.

**Battery** and its diagnostic **Battery Voltage** are sensors on the device, in passive mode
only: the broadcast carries the voltage, but the active-mode reply has no field known to be the
battery. The level is a rough estimate for three alkaline AAA cells, from 100% at 4.8 V to 0% at
3.3 V (1.1 V a cell). Rechargeable NiMH cells read lower for the same charge, about 3.6 to 4.0 V
full, so they show a lower level than they have.

## Updating

HACS offers the update itself. A manual install updates by running the command
above again — it replaces the integration in place.

## Development

```sh
brew install python
make setup
```

`make setup` creates `.venv`, installs both requirement files, and writes the
`.env` that VS Code reads.

| Target            | What it does                                          |
| ----------------- | ----------------------------------------------------- |
| `make format`     | Rewrites `custom_components` and `tests` with black and isort |
| `make lint`       | black, flake8, pyright and isort in check-only mode    |
| `make test`       | pytest on the current interpreter                     |
| `make test-cov`   | pytest with an HTML coverage report in `coverage/`     |
| `make tox`        | The full suite on every interpreter in `tox.ini`       |
| `make prepublish` | `lint` and `tox` together — the gate CI enforces       |

CI runs `make setup`, `make lint`, then tox, so `make prepublish` is the same
gate on your machine.

## Releasing

The version appears in both `manifest.json` and `pyproject.toml`, and a test
fails if they disagree.

1. Bump `version` in `custom_components/vivosun_thermo/manifest.json` and
   in `pyproject.toml` to the same value.
2. Run `make prepublish`. This must pass on every supported interpreter before
   anything is tagged.
3. Commit the bump, then tag it and push both:

    ```sh
    git tag 1.0.2
    git push origin main --tags
    ```

4. Publish a GitHub release for that tag. HACS reads the tag name of the latest
   **release** — a pushed tag on its own is invisible to it — and Home Assistant
   reads `manifest.json`, so the tag and that field must match.

## License

This project is licensed under the **MIT License**. See the `LICENSE` file for details.
