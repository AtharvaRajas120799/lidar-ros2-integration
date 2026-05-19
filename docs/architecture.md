# Integration Architecture & Network Configuration

## System Overview

This document describes the complete integration architecture for connecting
a Valeo SCALA LiDAR sensor to a ROS2-based robotic platform.

## Network Topology

```
                    Ethernet (Direct Connection)
                    
┌──────────────┐    Cat5e Cable    ┌──────────────────────┐
│  SCALA LiDAR │ ────────────────► │   Host Machine       │
│              │                   │   Ubuntu 20.04       │
│  IP: Auto    │   UDP Multicast   │   IP: 192.168.1.123  │
│  Port: 22017 │   224.111.111.111 │   ROS2 Foxy          │
└──────────────┘                   └──────────────────────┘
                                            │
                                            │ ROS2 Topic
                                            │ /scala_decoder_sdk_points
                                            │ (sensor_msgs/PointCloud2)
                                            │ 25 Hz
                                            ▼
                                   ┌──────────────────────┐
                                   │   RViz2              │
                                   │   3D Point Cloud     │
                                   │   Visualization      │
                                   └──────────────────────┘
```

## Data Flow

1. SCALA sensor generates 3D scan at 25 Hz
2. Raw data transmitted via UDP multicast (224.111.111.111:22017)
3. Decoder node receives UDP packets on host machine
4. Packets decoded into PCL PointCloud structure
5. Converted to sensor_msgs/PointCloud2 ROS2 message
6. Published on `/scala_decoder_sdk_points` topic
7. RViz2 subscribes and renders real-time 3D visualization

## Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| HostIP | 192.168.1.123 | Static IP of host machine |
| HostPort | 22017 | UDP port for sensor data |
| MulticastIP | 224.111.111.111 | Multicast group address |
| PointCloudType | Scala2Double | Sensor variant configuration |
| Buffer Size | 2097152 (2 MB) | OS receive buffer for stable 25 Hz |

## Troubleshooting Guide

### No packets received
1. Check physical Ethernet connection
2. Verify sensor power (LED indicators)
3. Confirm IP configuration: `ip addr show`
4. Test with: `tcpdump -i eth0 udp port 22017`

### Frame drops / incomplete point clouds
1. Increase buffer: `sudo sysctl -w net.core.rmem_max=2097152`
2. Check CPU load during operation
3. Verify no firewall blocking multicast

### RViz2 shows no data
1. Check topic: `ros2 topic echo /scala_decoder_sdk_points`
2. Verify frequency: `ros2 topic hz /scala_decoder_sdk_points`
3. Confirm fixed frame setting in RViz2
