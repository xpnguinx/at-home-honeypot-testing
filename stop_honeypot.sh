#!/bin/bash
# Stop WiFi Honeypot

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Stopping WiFi Honeypot...${NC}\n"

# Check if running as root
if [[ $EUID -ne 0 ]]; then
   echo -e "${RED}Error: This script must be run as root${NC}"
   echo -e "Please run: ${YELLOW}sudo $0${NC}"
   exit 1
fi

echo -e "${GREEN}[1/5]${NC} Stopping Python server..."
pkill -f honeypot_server.py || true

echo -e "${GREEN}[2/5]${NC} Stopping dnsmasq..."
killall dnsmasq 2>/dev/null || true

echo -e "${GREEN}[3/5]${NC} Stopping hostapd..."
killall hostapd 2>/dev/null || true

echo -e "${GREEN}[4/5]${NC} Flushing iptables..."
iptables -t nat -F
iptables -F

echo -e "${GREEN}[5/5]${NC} Restarting NetworkManager..."
systemctl start NetworkManager 2>/dev/null || true

echo -e "\n${GREEN}Honeypot stopped successfully${NC}\n"
