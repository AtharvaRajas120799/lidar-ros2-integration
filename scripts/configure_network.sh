#!/bin/bash
# =============================================================================
# Network Configuration Script for SCALA LiDAR Sensor Integration
# Author: Atharva Rajas
# Date: November 2025
#
# This script configures the host machine's network interface for direct
# Ethernet communication with a Valeo SCALA LiDAR sensor.
# =============================================================================

set -e

# --- Configuration ---
HOST_IP="192.168.1.123"
NETMASK="255.255.255.0"
MULTICAST_IP="224.111.111.111"
SENSOR_PORT=22017
BUFFER_SIZE=2097152  # 2 MB - prevents frame drops at 25 Hz

# --- Colors for output ---
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}=== SCALA LiDAR Network Configuration ===${NC}"
echo ""

# Step 1: Detect Ethernet interface
ETH_INTERFACE=$(ip link show | grep -E "^[0-9]+: (eth|enp|eno)" | head -1 | awk -F: '{print $2}' | tr -d ' ')

if [ -z "$ETH_INTERFACE" ]; then
    echo -e "${RED}ERROR: No Ethernet interface found.${NC}"
    echo "Available interfaces:"
    ip link show | grep -E "^[0-9]+:" | awk -F: '{print "  " $2}'
    exit 1
fi

echo -e "${YELLOW}Detected interface: ${ETH_INTERFACE}${NC}"

# Step 2: Configure static IP
echo "Configuring static IP: ${HOST_IP}..."
sudo ip addr flush dev ${ETH_INTERFACE}
sudo ip addr add ${HOST_IP}/${NETMASK} dev ${ETH_INTERFACE}
sudo ip link set ${ETH_INTERFACE} up
echo -e "${GREEN}✓ Static IP configured${NC}"

# Step 3: Join multicast group
echo "Joining multicast group: ${MULTICAST_IP}..."
sudo ip route add ${MULTICAST_IP}/32 dev ${ETH_INTERFACE} 2>/dev/null || true
echo -e "${GREEN}✓ Multicast route added${NC}"

# Step 4: Increase receive buffer size
echo "Setting network buffer to ${BUFFER_SIZE} bytes..."
sudo sysctl -w net.core.rmem_max=${BUFFER_SIZE} > /dev/null
sudo sysctl -w net.core.rmem_default=${BUFFER_SIZE} > /dev/null
echo -e "${GREEN}✓ Buffer size optimized${NC}"

# Step 5: Verify configuration
echo ""
echo -e "${GREEN}=== Configuration Summary ===${NC}"
echo "Interface:    ${ETH_INTERFACE}"
echo "Host IP:      ${HOST_IP}"
echo "Multicast:    ${MULTICAST_IP}:${SENSOR_PORT}"
echo "Buffer Size:  ${BUFFER_SIZE} bytes"
echo ""

# Step 6: Test connectivity
echo "Listening for sensor packets (5 seconds)..."
timeout 5 tcpdump -i ${ETH_INTERFACE} -c 5 udp port ${SENSOR_PORT} 2>/dev/null && \
    echo -e "${GREEN}✓ Sensor packets detected!${NC}" || \
    echo -e "${YELLOW}⚠ No packets detected. Check sensor power and cable.${NC}"

echo ""
echo -e "${GREEN}Network configuration complete. Ready for ROS2 launch.${NC}"
