# Hardware Control Scaffold

JARVIS can parse smart-room commands today, but real device control is disabled by default.

Supported future adapters:

- `serial`: wired Arduino/ESP32 over USB serial.
- `http`: ESP32 or another microcontroller on the local network.
- `disabled`: default mode.

## Safety Defaults

```json
{
  "hardware_control_enabled": false,
  "hardware_dry_run": true,
  "hardware_adapter": "disabled"
}
```

With these defaults JARVIS never sends commands to a real device. It only reports what it would do.

## Wired Arduino Example

```json
{
  "hardware_control_enabled": true,
  "hardware_dry_run": true,
  "hardware_adapter": "serial",
  "hardware_serial_port": "COM3",
  "hardware_serial_baud": 115200
}
```

Set `hardware_dry_run` to `false` only after testing the Arduino sketch manually.

## ESP32 Network Example

```json
{
  "hardware_control_enabled": true,
  "hardware_dry_run": true,
  "hardware_adapter": "http",
  "hardware_http_base_url": "http://<esp32-ip>"
}
```

JARVIS sends only allowlisted room commands such as `LIGHT_ON`, `LIGHT_OFF`, `FAN_ON`, and `FAN_OFF`.

## Expected Device API

For HTTP mode, the device should accept:

```text
POST /command?cmd=LIGHT_ON
Content-Type: application/json

{"command": "LIGHT_ON"}
```

For serial mode, the device receives one line:

```text
LIGHT_ON
```

## Starter Sketch

The starter Arduino/ESP32 sketch is included here:

```text
hardware/arduino_esp32_lights/arduino_esp32_lights.ino
```

It supports:

- USB serial commands on Arduino and ESP32.
- Optional ESP32 HTTP control at `/command?cmd=LIGHT_ON`.
- `LIGHT_ON`, `LIGHT_OFF`, `FAN_ON`, `FAN_OFF`, and `SCENE:<name>`.

The sketch uses placeholder WiFi values:

```cpp
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
```

Do not commit real WiFi credentials.

## Current Voice Commands

- `ışığı aç`
- `ışığı kapat`
- `fanı aç`
- `fanı kapat`
- `turn on the light`
- `turn off the fan`
