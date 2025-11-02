#!/bin/bash
# WiFi Honeypot Startup Script
# Educational security project for learning about network security

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
INTERFACE="wlan0"
IP_ADDRESS="10.0.0.1"
NETMASK="255.255.255.0"
HONEYPOT_DIR="/home/raspbrain/Desktop/home-testing"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   WiFi Honeypot - l_testing${NC}"
echo -e "${BLUE}   Educational Security Project${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}Error: This script must be run as root${NC}"
   echo -e "Please run: ${YELLOW}sudo $0${NC}"
   exit 1
fi

# Check if interface exists
if ! ip link show $INTERFACE &> /dev/null; then
    echo -e "${RED}Error: Interface $INTERFACE not found${NC}"
    exit 1
fi

echo -e "${GREEN}[1/7]${NC} Stopping conflicting services..."
systemctl stop NetworkManager 2>/dev/null || true
systemctl stop wpa_supplicant 2>/dev/null || true
killall hostapd 2>/dev/null || true
killall dnsmasq 2>/dev/null || true

echo -e "${GREEN}[2/7]${NC} Configuring network interface..."
ip addr flush dev $INTERFACE
ip addr add ${IP_ADDRESS}/24 dev $INTERFACE
ip link set $INTERFACE up

echo -e "${GREEN}[3/7]${NC} Enabling IP forwarding..."
echo 1 > /proc/sys/net/ipv4/ip_forward

echo -e "${GREEN}[4/7]${NC} Configuring iptables for NAT..."
iptables -t nat -F
iptables -F
iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
iptables -A FORWARD -i $INTERFACE -o eth0 -j ACCEPT
iptables -A FORWARD -i eth0 -o $INTERFACE -m state --state RELATED,ESTABLISHED -j ACCEPT

# Redirect HTTP traffic to our server
iptables -t nat -A PREROUTING -i $INTERFACE -p tcp --dport 80 -j DNAT --to-destination ${IP_ADDRESS}:8081
iptables -t nat -A PREROUTING -i $INTERFACE -p tcp --dport 443 -j DNAT --to-destination ${IP_ADDRESS}:8081

echo -e "${GREEN}[5/7]${NC} Starting hostapd (Access Point)..."
hostapd -B ${HONEYPOT_DIR}/hostapd.conf

sleep 2

echo -e "${GREEN}[6/7]${NC} Starting dnsmasq (DHCP/DNS)..."
dnsmasq -C ${HONEYPOT_DIR}/dnsmasq.conf

sleep 2

echo -e "${GREEN}[7/7]${NC} Starting Python honeypot server..."
cd ${HONEYPOT_DIR}
python3 honeypot_server.py &
HONEYPOT_PID=$!

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Honeypot is now running!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "Network Name:   ${YELLOW}l_testing${NC}"
echo -e "Password:       ${YELLOW}testingpassword${NC}"
echo -e "Server IP:      ${YELLOW}${IP_ADDRESS}:8081${NC}"
echo -e "Database:       ${YELLOW}${HONEYPOT_DIR}/honeypot.db${NC}"
echo ""
echo -e "${BLUE}To monitor activity:${NC}"
echo -e "  python3 ${HONEYPOT_DIR}/honeypot_monitor.py"
echo ""
echo -e "${BLUE}To stop the honeypot:${NC}"
echo -e "  ${HONEYPOT_DIR}/stop_honeypot.sh"
echo ""
echo -e "${YELLOW}Note: All connections and interactions are being logged${NC}"
echo -e "${GREEN}========================================${NC}\n"

# Keep script running
wait $HONEYPOT_PID
