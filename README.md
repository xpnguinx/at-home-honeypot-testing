# WiFi Honeypot - Educational Security Project

A comprehensive WiFi honeypot system for learning about network security, captive portals, and data logging. This project creates a fake WiFi access point that captures and logs all connection attempts and user interactions.

![Platform](https://img.shields.io/badge/platform-Raspberry%20Pi-red)
![Python](https://img.shields.io/badge/python-3.x-blue)
![License](https://img.shields.io/badge/license-Educational-green)

## 🎯 Project Overview

This honeypot creates a fully functional WiFi access point with a captive portal that:
- Broadcasts a WiFi network named **l_testing**
- Intercepts all HTTP/HTTPS traffic
- Presents a convincing login portal
- Logs all connection attempts and form submissions
- Provides real-time monitoring via GUI dashboard
- Stores all data in SQLite database

**Network Credentials:**
- **SSID:** l_testing
- **Password:** testingpassword

---

## ✨ Features

### Captive Portal
- Professional-looking WiFi login page
- Captures usernames, passwords, and device information
- Redirects all DNS queries to the portal
- Logs user agents, IP addresses, and timestamps

### Real-Time Monitoring Dashboard
- Live statistics (total connections, login attempts, unique IPs)
- Tabbed interface with three views:
  - **Connections Tab:** All HTTP requests with timestamps
  - **Login Attempts Tab:** Captured credentials and form data
  - **Live Log Tab:** Real-time activity stream
- Auto-refresh every 5 seconds
- Export data to JSON
- Clear database functionality

### Data Collection
All captured data is stored in `honeypot.db` (SQLite):
- Connection timestamps
- IP addresses
- User agents (browser/device info)
- Requested URLs
- Form submissions (usernames, passwords, device types)
- DNS queries (prepared for future enhancement)

---

## 📋 Requirements

### Hardware
- Raspberry Pi (tested on Pi 500)
- WiFi interface (wlan0)

### Software
Pre-installed on Raspberry Pi OS:
- Python 3.x
- hostapd (access point daemon)
- dnsmasq (DHCP/DNS server)
- iptables (firewall/NAT)
- tkinter (GUI framework)

### Verify Installation
```bash
which hostapd dnsmasq python3
iw dev  # Should show wlan0
```

---

## 🚀 Quick Start

### 1. Start the Honeypot
```bash
sudo ./start_honeypot.sh
```

This script will:
1. Stop conflicting network services
2. Configure wlan0 interface (10.0.0.1/24)
3. Enable IP forwarding
4. Set up iptables rules for traffic redirection
5. Start hostapd (WiFi access point)
6. Start dnsmasq (DHCP/DNS server)
7. Launch Python captive portal server

**Expected Output:**
```
========================================
   WiFi Honeypot - l_testing
   Educational Security Project
========================================

[1/7] Stopping conflicting services...
[2/7] Configuring network interface...
[3/7] Enabling IP forwarding...
[4/7] Configuring iptables for NAT...
[5/7] Starting hostapd (Access Point)...
[6/7] Starting dnsmasq (DHCP/DNS)...
[7/7] Starting Python honeypot server...

========================================
   Honeypot is now running!
========================================
Network Name:   l_testing
Password:       testingpassword
Server IP:      10.0.0.1:8080
Database:       /home/raspbrain/Desktop/home-testing/honeypot.db
```

### 2. Launch Monitoring Dashboard
Open a **new terminal** and run:
```bash
python3 honeypot_monitor.py
```

The GUI will display:
- Real-time connection statistics
- All captured data in organized tabs
- Live activity feed
- Export and database management tools

### 3. Connect a Test Device
From another device:
1. Scan for WiFi networks
2. Connect to **l_testing**
3. Enter password: **testingpassword**
4. Open a web browser
5. Any HTTP request will redirect to the captive portal
6. Submit the login form to test data capture

### 4. Monitor the Data
Watch the GUI dashboard update with:
- New connection entries
- Captured login credentials
- Live activity logs

### 5. Stop the Honeypot
```bash
sudo ./stop_honeypot.sh
```

This will clean up all processes and restore network services.

---

## 📁 Project Structure

```
home-testing/
├── honeypot_server.py      # Main captive portal web server
├── honeypot_monitor.py     # GUI monitoring dashboard
├── honeypot.db             # SQLite database (auto-created)
├── hostapd.conf            # WiFi access point configuration
├── dnsmasq.conf            # DHCP/DNS server configuration
├── start_honeypot.sh       # Startup script (requires root)
├── stop_honeypot.sh        # Shutdown script (requires root)
├── USAGE.txt               # Quick reference guide
└── README.md               # This file
```

---

## 🔍 How It Works

### Network Architecture

```
[Client Device]
       ↓
  (Connects to l_testing WiFi)
       ↓
[hostapd] ← Broadcasts WiFi (WPA2)
       ↓
[dnsmasq] ← Assigns IP via DHCP (10.0.0.10-100)
       ↓
[iptables] ← Redirects all HTTP/HTTPS → port 8080
       ↓
[honeypot_server.py] ← Captive portal + logging
       ↓
[honeypot.db] ← SQLite storage
       ↓
[honeypot_monitor.py] ← Real-time GUI dashboard
```

### Traffic Flow

1. **Device Connection:**
   - Client connects to l_testing WiFi
   - dnsmasq assigns IP address (10.0.0.10-10.0.0.100)
   - Gateway is set to 10.0.0.1 (Raspberry Pi)

2. **DNS Hijacking:**
   - All DNS queries are redirected to 10.0.0.1
   - dnsmasq returns 10.0.0.1 for ALL domains

3. **HTTP Interception:**
   - iptables redirects ports 80 and 443 to port 8080
   - Python server captures all HTTP requests

4. **Captive Portal:**
   - Server presents login page for any request
   - Logs connection details to database
   - Captures form submissions

5. **Data Storage:**
   - All interactions stored in SQLite
   - Real-time display in GUI monitor

---

## 📊 What Gets Logged

### Connections Table
```sql
- id (auto-increment)
- timestamp (ISO format)
- ip_address (client IP)
- user_agent (browser/device info)
- request_path (requested URL)
```

### Submissions Table
```sql
- id (auto-increment)
- timestamp (ISO format)
- ip_address (client IP)
- form_data (JSON encoded)
- submission_type (login_attempt, GET_params, etc.)
```

### Example Captured Data

**Connection Log:**
```
2025-10-26 14:32:15 | 10.0.0.45 | Mozilla/5.0 (iPhone; CPU...) | /
2025-10-26 14:32:18 | 10.0.0.45 | Mozilla/5.0 (iPhone; CPU...) | /login
```

**Login Attempt:**
```json
{
  "timestamp": "2025-10-26T14:32:20",
  "ip_address": "10.0.0.45",
  "form_data": {
    "username": ["user@email.com"],
    "password": ["password123"],
    "device_type": ["phone"]
  },
  "submission_type": "login_attempt"
}
```

---

## 🖥️ GUI Dashboard Features

### Statistics Panel
- **Total Connections:** Running count of all HTTP requests
- **Login Attempts:** Number of form submissions
- **Unique IP Addresses:** Distinct clients connected
- **Last Activity:** Timestamp of most recent interaction

### Connections Tab
Displays all HTTP requests in a sortable table:
- Timestamp
- IP Address
- User Agent
- Request Path

### Login Attempts Tab
Shows all form submissions with:
- Timestamp
- IP Address
- Submission Type
- Complete form data (usernames, passwords, etc.)

### Live Log Tab
Real-time activity stream showing:
- System events
- New connections
- Database operations
- Errors and warnings

### Control Buttons
- **Refresh:** Manual data update
- **Clear Database:** Remove all logged data
- **Export Data:** Save to JSON file
- **Auto-refresh:** Toggle 5-second auto-update

---

## 🛠️ Configuration

### Change WiFi Network Name
Edit `hostapd.conf`:
```conf
ssid=your_network_name
```

### Change WiFi Password
Edit `hostapd.conf`:
```conf
wpa_passphrase=your_password
```

### Change IP Range
Edit `dnsmasq.conf`:
```conf
dhcp-range=10.0.0.10,10.0.0.100,255.255.255.0,24h
```

### Change Server Port
Edit `honeypot_server.py`:
```python
def run_server(port=8080):  # Change port here
```

And update iptables rules in `start_honeypot.sh`:
```bash
iptables -t nat -A PREROUTING -i $INTERFACE -p tcp --dport 80 -j DNAT --to-destination ${IP_ADDRESS}:YOUR_PORT
```

### Customize Portal Page
Edit the HTML in `honeypot_server.py` within the `do_GET()` method.

---

## 🐛 Troubleshooting

### Honeypot Won't Start

**Problem:** "Interface wlan0 not found"
```bash
# Check available interfaces
iw dev

# If wlan0 doesn't exist, update INTERFACE in start_honeypot.sh
```

**Problem:** Permission denied
```bash
# Ensure you're running as root
sudo ./start_honeypot.sh
```

**Problem:** hostapd fails to start
```bash
# Check if another process is using the interface
sudo systemctl stop NetworkManager
sudo systemctl stop wpa_supplicant
sudo killall hostapd
```

### Devices Can't Connect

**Problem:** WiFi network not visible
```bash
# Verify hostapd is running
ps aux | grep hostapd

# Check interface status
ip addr show wlan0
```

**Problem:** Can't get IP address
```bash
# Verify dnsmasq is running
ps aux | grep dnsmasq

# Check DHCP logs
tail -f /var/log/syslog | grep dnsmasq
```

### Captive Portal Not Appearing

**Problem:** Browser doesn't redirect
```bash
# Verify iptables rules
sudo iptables -t nat -L -n -v

# Check Python server is running
ps aux | grep honeypot_server

# Test server directly
curl http://10.0.0.1:8080
```

### GUI Won't Start

**Problem:** Database not found
```bash
# Ensure honeypot server has run at least once
# It creates the database automatically
```

**Problem:** tkinter not available
```bash
# Install tkinter
sudo apt-get install python3-tk
```

### View Logs
```bash
# System logs
journalctl -xe

# dnsmasq logs (if configured)
tail -f /var/log/syslog | grep dnsmasq

# Python server output (runs in foreground via start script)
```

---

## ⚖️ Legal & Ethical Considerations

### ⚠️ IMPORTANT

This tool is designed for **EDUCATIONAL PURPOSES ONLY**.

**Legal Use Cases:**
- ✅ Learning about network security on your own network
- ✅ Testing your own devices with explicit knowledge
- ✅ Cybersecurity education and training
- ✅ Demonstrating captive portal vulnerabilities
- ✅ Research in controlled environments

**ILLEGAL Use Cases:**
- ❌ Capturing credentials without explicit consent
- ❌ Deploying in public spaces
- ❌ Impersonating legitimate networks
- ❌ Any malicious or unauthorized interception

**Best Practices:**
- Only run on networks you own/control
- Inform all participants that it's a honeypot
- Include disclaimer on the portal page (already included)
- Don't use this to harvest real credentials
- Secure the database with appropriate permissions
- Delete captured data after testing

**Legal Disclaimer:**
The creators of this software are not responsible for any misuse or damage caused by this program. Users are solely responsible for ensuring compliance with all applicable laws and regulations.

---

## 🎓 Educational Value

### What You'll Learn

1. **WiFi Access Points:**
   - How WPA2 authentication works
   - hostapd configuration
   - Wireless network architecture

2. **Captive Portals:**
   - DNS hijacking techniques
   - HTTP interception
   - Browser captive portal detection

3. **Network Services:**
   - DHCP server configuration (dnsmasq)
   - DNS server manipulation
   - NAT and IP forwarding

4. **Web Security:**
   - Form data capture
   - HTTP request analysis
   - User agent fingerprinting

5. **Data Logging:**
   - SQLite database design
   - Real-time data collection
   - Log analysis and monitoring

6. **Python Development:**
   - HTTP server implementation
   - GUI development with tkinter
   - Database integration

---

## 🚀 Future Enhancements

### Potential Features to Add

- [ ] **DNS Query Logging:** Track all DNS requests to see what sites users try to visit
- [ ] **SSL Certificate Capture:** Log HTTPS certificate acceptance
- [ ] **MAC Address Tracking:** Identify devices by hardware address
- [ ] **Multiple Portal Templates:** Different phishing scenarios (coffee shop, hotel, airport)
- [ ] **Geolocation Logging:** Track approximate device locations
- [ ] **Email Notifications:** Alert on new connections
- [ ] **Packet Capture:** Full tcpdump integration for deep analysis
- [ ] **API Integration:** Send data to external analysis tools
- [ ] **Session Tracking:** Follow individual user journeys
- [ ] **Automated Reporting:** Generate security reports
- [ ] **Docker Container:** Easy deployment package
- [ ] **Web-based Dashboard:** Access monitor from any device
- [ ] **Multi-language Portals:** Different language login pages
- [ ] **Custom Branding:** Impersonate specific networks (for authorized testing)

### Code Examples for Extensions

**Add DNS Query Logging:**
```python
# In honeypot_server.py, add DNS capture
def log_dns_query(domain, ip):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO dns_queries (timestamp, ip_address, domain)
        VALUES (?, ?, ?)
    ''', (datetime.now().isoformat(), ip, domain))
    conn.commit()
    conn.close()
```

**Add Email Alerts:**
```python
import smtplib
from email.mime.text import MIMEText

def send_alert(subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = 'honeypot@example.com'
    msg['To'] = 'admin@example.com'

    with smtplib.SMTP('localhost') as server:
        server.send_message(msg)
```

---

## 🤝 Contributing

Since this is an educational project, consider:

1. **Experiment and modify** - Change portal designs, add features
2. **Document your findings** - Keep notes on what you learn
3. **Share knowledge responsibly** - Help others learn defensive security
4. **Report issues** - If something doesn't work, troubleshoot and document

---

## 📚 Resources

### Learn More About

- **WiFi Security:**
  - [WPA2 Protocol](https://en.wikipedia.org/wiki/Wi-Fi_Protected_Access)
  - [Evil Twin Attacks](https://www.kaspersky.com/resource-center/definitions/what-is-an-evil-twin-attack)

- **Captive Portals:**
  - [RFC 8910 - Captive Portal Architecture](https://datatracker.ietf.org/doc/html/rfc8910)
  - [How Captive Portals Work](https://blog.cloudflare.com/captive-portals/)

- **Network Security:**
  - [OWASP Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
  - [Kali Linux WiFi Attacks](https://www.kali.org/docs/wireless/)

- **Python Web Servers:**
  - [http.server Documentation](https://docs.python.org/3/library/http.server.html)
  - [SQLite with Python](https://docs.python.org/3/library/sqlite3.html)

---

## 📝 License

This project is released for **educational purposes only**. Use responsibly and ethically.

---

## 👨‍🎓 About This Project

Created as an educational tool for learning about:
- Network security fundamentals
- WiFi attack vectors and defensive strategies
- Captive portal mechanics
- Data logging and analysis
- Ethical hacking concepts

**Platform:** Raspberry Pi 500 (8GB)
**Language:** Python 3.x
**Database:** SQLite3
**GUI Framework:** tkinter

---

## ❓ FAQ

**Q: Is this safe to run?**
A: Yes, when used responsibly on your own network. It won't harm devices, just logs connections.

**Q: Can I use this on my university/work network?**
A: No. Only use on networks you own or have explicit permission to test.

**Q: Will antivirus software detect this?**
A: Possibly, as it exhibits honeypot/monitoring behavior. This is normal for security tools.

**Q: Can I change the portal appearance?**
A: Yes! Edit the HTML in `honeypot_server.py` to customize the look.

**Q: How do I access the database directly?**
A: Use `sqlite3 honeypot.db` from terminal, then run SQL queries.

**Q: Does this work on other Linux systems?**
A: Yes, any Linux system with WiFi capability and the required packages.

**Q: Can I run multiple honeypots?**
A: Yes, but you'll need multiple WiFi interfaces or virtual interfaces.

**Q: How much data can the database store?**
A: SQLite can handle gigabytes of data. Monitor disk space on your Pi.

---

## 🎯 Quick Command Reference

```bash
# Start honeypot
sudo ./start_honeypot.sh

# Launch GUI monitor
python3 honeypot_monitor.py

# Stop honeypot
sudo ./stop_honeypot.sh

# View database
sqlite3 honeypot.db "SELECT * FROM connections;"

# Check if running
ps aux | grep -E 'hostapd|dnsmasq|honeypot'

# View system logs
journalctl -xe | grep -E 'hostapd|dnsmasq'

# Test server
curl http://10.0.0.1:8080
```

---

**Happy Learning! 🎓🔒**

Remember: With great power comes great responsibility. Use this knowledge to defend, not attack.

This is only to be used for learning, anything else is not cool.