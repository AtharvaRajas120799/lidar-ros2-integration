# LiDAR Sensor Integration & Real-Time Point Cloud Visualization on ROS2

A self-initiated project to integrate a Valeo SCALA LiDAR sensor into a ROS2 (Foxy) platform, stream raw Ethernet packets via TCP/IP, decode them into 3D point clouds, and visualize the output in real-time using RViz2.

> **Note:** This repository documents the integration process, network configuration, and system architecture. The Valeo SCALA Decoder SDK is proprietary and not included. This project demonstrates the engineering methodology and hands-on work involved in bringing a LiDAR sensor from unboxed to fully operational.

## 🎯 What This Project Does

1. **Connects** to a Valeo SCALA LiDAR sensor over Ethernet (UDP multicast)
2. **Decodes** raw sensor packets into structured 3D point cloud data
3. **Publishes** `sensor_msgs/PointCloud2` messages on a ROS2 topic at 25 Hz
4. **Visualizes** the live point cloud stream in RViz2

## 🏗️ System Architecture

```
┌──────────────┐     UDP/Multicast      ┌──────────────────┐     ROS2 Topic     ┌─────────┐
│  SCALA LiDAR │ ──────────────────────► │  Decoder Node    │ ─────────────────► │  RViz2  │
│  (Hardware)  │   224.111.111.111:22017 │  (C++ / ROS2)    │  /scala_points    │  (3D)   │
└──────────────┘                        └──────────────────┘                    └─────────┘
```

## 🔧 What I Built & Configured

### Network Configuration
- Configured a static IP (`192.168.1.123`) on the host machine for direct Ethernet connection to the sensor
- Set up UDP multicast reception on `224.111.111.111:22017`
- Tuned OS network buffer sizes (`net.core.rmem_max`, `net.core.rmem_default`) to 2 MB to prevent frame drops at 25 Hz scan rate
- Verified connectivity using `tcpdump` and `wireshark` before ROS2 integration

### ROS2 Workspace Setup
- Created a `colcon` workspace from scratch on Ubuntu 20.04 with ROS2 Foxy
- Resolved all dependencies: `rclcpp`, `pcl_conversions`, `sensor_msgs`, PCL library
- Built and tested the decoder node with `colcon build --symlink-install`
- Created a launch file (`run_foxy_launch.py`) that starts both the decoder node and RViz2 with pre-configured visualization settings

### Sensor Bring-Up & Validation
- Performed initial hardware setup: physical mounting, Ethernet cabling, power supply verification
- Validated sensor output by inspecting raw UDP packets and confirming scan structure
- Configured RViz2 with a custom `.rviz` config file for optimal point cloud visualization (topic subscription, fixed frame, point size, color mapping)
- Tested with both SCALA 1 and SCALA 2 sensor variants

### Troubleshooting & Optimization
- Diagnosed and resolved frame drop issues by increasing OS receive buffer sizes
- Fixed IP configuration mismatches between sensor and host
- Debugged ROS2 topic publishing issues using `ros2 topic echo` and `ros2 topic hz`
- Achieved stable 25 Hz point cloud streaming with complete scan coverage

## 📋 Technical Stack

| Component | Technology |
|-----------|-----------|
| Sensor | Valeo SCALA LiDAR (1 & 2) |
| OS | Ubuntu 20.04 LTS |
| Middleware | ROS2 Foxy Fitzroy |
| Language | C++ (node), Python (launch file) |
| Communication | UDP Multicast, TCP/IP |
| Visualization | RViz2, PointCloud2 |
| Build System | colcon, CMake, ament |
| Libraries | PCL, pcl_conversions, rclcpp |

## 🚀 How to Run (General Steps)

```bash
# 1. Configure network interface for sensor connection
sudo ifconfig eth0 192.168.1.123 netmask 255.255.255.0

# 2. Increase network buffer (recommended for 25 Hz LiDAR)
sudo sysctl -w net.core.rmem_max=2097152
sudo sysctl -w net.core.rmem_default=2097152

# 3. Source ROS2 and build workspace
source /opt/ros/foxy/setup.bash
cd ~/Dev_ws
colcon build --symlink-install

# 4. Launch sensor node + RViz2
source install/setup.bash
ros2 launch scala_decoder_sdk_publisher run_foxy_launch.py
```

## 📊 Results

- **Stable 25 Hz** point cloud streaming achieved
- **Zero frame drops** after buffer optimization
- **Real-time 3D visualization** in RViz2 with ~100ms latency
- Successfully validated with both SCALA 1 and SCALA 2 sensors

## 🧠 What I Learned

- End-to-end sensor integration: from physical setup to real-time data visualization
- Network-level debugging for high-frequency sensor data (UDP multicast, buffer tuning)
- ROS2 workspace management, node lifecycle, and launch file configuration
- The importance of systematic validation — checking each layer (network → decode → publish → visualize) independently before integrating

## 📝 Context

This was a **self-initiated project** during my M.Eng. Mechatronics & Robotics program at Hochschule Schmalkalden (Oct–Nov 2025). I wanted to understand the full pipeline of how a LiDAR sensor goes from raw hardware to usable 3D data in a robotic system. The skills I built here directly informed my subsequent work at Valeo and my master thesis on 3D object recognition at TU Munich.

## 👤 Author

**Atharva Rajas**  
M.Eng. Mechatronics & Robotics | Hochschule Schmalkalden  
[LinkedIn](https://www.linkedin.com/in/atharvarajas) | atharvarajas@gmail.com
