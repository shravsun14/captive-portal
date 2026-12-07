# Captive Portal

A Raspberry Pi Wi-Fi setup portal for headless devices. When the Pi has no internet connection, the service creates a temporary access point, serves a network selection page, and lets a user connect the device to an available Wi-Fi network.

The project uses NetworkManager (`nmcli`), a small Flask page, and Python DNS/DHCP responders. It is intended for a controlled local setup network.

## Requirements

- Raspberry Pi running Raspberry Pi OS with NetworkManager
- Wi-Fi interface available as `wlan0`
- Python 3 and Flask
- Root privileges to manage the access point and bind DNS, DHCP, and HTTP ports

Install Flask with the system package manager:

```bash
sudo apt update
sudo apt install python3-flask network-manager
```

## Run

From the project folder on the Pi:

```bash
sudo python3 wifi-portal.py
```

The page is available at `http://10.42.0.1/` while the setup hotspot is active. The hotspot name and portal address are set near the top of `wifi-portal.py`.

To install the included systemd service, place the project at `/opt/captive-portal`, then run:

```bash
sudo cp wifi_portal.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now wifi_portal.service
```

View service output with `sudo journalctl -u wifi_portal.service -f`.

## Network behavior

The portal checks connectivity with a ping to `8.8.8.8`. If offline, it configures a `10.42.0.0/24` hotspot and directs DNS queries to the portal. Connecting to another network uses the SSID and password entered in the form. Those values are passed to NetworkManager as command arguments and are not saved in the source files.

Use this only on a device and network you control. The setup portal accepts Wi-Fi credentials and has no user login. Stop the service when setup is complete if the hotspot is not needed.

## Credits

Coded by Shravan Sundar.
