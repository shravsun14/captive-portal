# Smart Plant Feeder: Headless Network Provisioner 🌿

**A Python-based Captive Portal for configuring Wi-Fi on headless Raspberry Pi devices.**

![Python](https://img.shields.io/badge/Python-3.9%2B-blue) ![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi-red) ![Status](https://img.shields.io/badge/Status-Prototype-green)

## 📖 Overview
The **Smart Plant Feeder** runs "headless" (without a monitor or keyboard). To allow non-technical users to connect the device to their home Wi-Fi, this project implements a **Captive Portal** mechanism.

When the device boots without internet access, it broadcasts a hotspot (`Smart Plant Feeder`). Connecting to this hotspot and visiting any URL automatically redirects the user to a configuration page where they can select their home Wi-Fi credentials.

## ✨ Key Features
* **Zero-Config Startup:** Automatically detects internet connectivity on boot.
* **Custom Network Stack:** Implements a raw-socket **DNS** and **DHCP** server in Python to bypass OS-level conflicts.
* **Captive Portal:** DNS Spoofing forces the device's login page to appear on connected phones (Android/iOS).
* **Web Interface:** A Flask-based UI scans for available networks and handles secure credential passing.
* **System Integration:** Runs as a high-priority `systemd` service with auto-recovery.

## 🏗 System Architecture
The system bypasses standard Linux networking tools (`dnsmasq`) to avoid race conditions.

1.  **Boot Check:** Pings `8.8.8.8`. If successful, runs normal operation.
2.  **Access Point Mode:** If offline, initializes `wlan0` in **Manual Mode** (Static IP `10.42.0.1`).
3.  **Service Launch:**
    * **DHCP Server (Port 67):** Manually assigns IPs (e.g., `10.42.0.50`) using a custom DORA handshake implementation.
    * **DNS Server (Port 53):** Resolves *all* domain queries to `10.42.0.1` to trigger the portal.
    * **Flask App (Port 80):** Serves the configuration UI.

## 🛠 Installation & Setup

### Prerequisites
* Raspberry Pi (Zero W, 3, 4, or 5)
* Raspberry Pi OS (Bookworm or newer)
* Python 3 with `flask` installed:
    ```bash
    sudo apt update
    sudo apt install python3-flask network-manager
    ```

### Deployment
1.  **Clone the Repository:**
    ```bash
    git clone [https://github.com/your-username/smart-plant-feeder.git](https://github.com/your-username/smart-plant-feeder.git)
    cd smart-plant-feeder
    ```

2.  **Install the Systemd Service:**
    Copy the service file to the system directory to ensure it starts on boot.
    ```bash
    sudo cp wifi_portal.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable wifi_portal.service
    sudo systemctl start wifi_portal.service
    ```

## 🧩 Technical Highlights (Coursework Evidence)

### Custom DHCP Implementation
Standard tools like `NetworkManager`'s Shared Mode often cause conflicts on Port 53/67. This project implements a **Raw Socket DHCP Server** from scratch.
* **Protocol:** UDP Broadcast
* **Handshake:** Supports the full **DORA** process (Discover $\rightarrow$ Offer $\rightarrow$ Request $\rightarrow$ Ack) to support strict clients like Apple iOS.
* **Conflict Resolution:** Uses `ipv4.method manual` to prevent the OS from launching conflicting instances of `dnsmasq`.

### User Interface
The UI uses **Jinja2 templating** to dynamically populate a dropdown menu of available Wi-Fi networks, reducing user error during setup.

## ⚠️ Troubleshooting

**Device connects but disconnects after 15 seconds?**
* This is usually a DHCP Handshake failure. The custom server logic has been updated to support the full **DORA** sequence required by Apple/Android devices.

**Portal page not loading?**
* Ensure your mobile data is turned **OFF**.
* Navigate to `http://10.42.0.1` manually if the popup does not trigger.

## 🤝 Attribution & AI Usage
*This project was developed for GCSE Design & Technology NEA.*

* **Student Developed:** System architecture, threading logic, Flask web server, systemd automation, and the Python implementation of the DORA state machine.
* **AI Assisted:** Generative AI was used to reference the specific **Hexadecimal Byte Structures** for the DNS and DHCP packet headers to ensure strict compliance with **RFC 1035** and **RFC 2131** standards.

## 📄 License
This project is open-source and available for educational use.
