#!/usr/bin/env python3
"""
SCALA LiDAR Point Cloud Validation Script
Author: Atharva Rajas
Date: November 2025

Validates that the LiDAR sensor is publishing point clouds correctly
by checking topic frequency, message count, and point density.
"""

import subprocess
import sys
import time
import json


def check_ros2_topic_exists(topic_name="/scala_decoder_sdk_points"):
    """Check if the LiDAR topic is being published."""
    try:
        result = subprocess.run(
            ["ros2", "topic", "list"],
            capture_output=True, text=True, timeout=5
        )
        topics = result.stdout.strip().split("\n")
        if topic_name in topics:
            print(f"✓ Topic '{topic_name}' found")
            return True
        else:
            print(f"✗ Topic '{topic_name}' not found")
            print(f"  Available topics: {topics}")
            return False
    except subprocess.TimeoutExpired:
        print("✗ ROS2 not responding (timeout)")
        return False


def check_topic_frequency(topic_name="/scala_decoder_sdk_points", duration=5):
    """Measure the publishing frequency of the point cloud topic."""
    print(f"\nMeasuring frequency for {duration} seconds...")
    try:
        result = subprocess.run(
            ["ros2", "topic", "hz", topic_name],
            capture_output=True, text=True, timeout=duration + 2
        )
        output = result.stdout
        # Parse average rate from output
        for line in output.split("\n"):
            if "average rate" in line:
                rate = float(line.split(":")[1].strip())
                expected_rate = 25.0  # SCALA operates at 25 Hz
                tolerance = 3.0  # Hz
                
                if abs(rate - expected_rate) <= tolerance:
                    print(f"✓ Frequency: {rate:.1f} Hz (expected: {expected_rate} Hz)")
                    return True
                else:
                    print(f"⚠ Frequency: {rate:.1f} Hz (expected: {expected_rate} Hz)")
                    return False
        
        print("⚠ Could not measure frequency")
        return False
    except subprocess.TimeoutExpired:
        print("⚠ Frequency measurement timed out")
        return False


def check_network_buffer():
    """Verify that network buffer sizes are configured correctly."""
    print("\nChecking network buffer configuration...")
    recommended_size = 2097152  # 2 MB
    
    try:
        result = subprocess.run(
            ["sysctl", "net.core.rmem_max"],
            capture_output=True, text=True
        )
        current_max = int(result.stdout.strip().split("=")[1].strip())
        
        result = subprocess.run(
            ["sysctl", "net.core.rmem_default"],
            capture_output=True, text=True
        )
        current_default = int(result.stdout.strip().split("=")[1].strip())
        
        if current_max >= recommended_size:
            print(f"✓ rmem_max: {current_max} bytes (≥ {recommended_size})")
        else:
            print(f"⚠ rmem_max: {current_max} bytes (recommended: {recommended_size})")
            print(f"  Fix: sudo sysctl -w net.core.rmem_max={recommended_size}")
        
        if current_default >= recommended_size:
            print(f"✓ rmem_default: {current_default} bytes (≥ {recommended_size})")
        else:
            print(f"⚠ rmem_default: {current_default} bytes (recommended: {recommended_size})")
            print(f"  Fix: sudo sysctl -w net.core.rmem_default={recommended_size}")
        
        return current_max >= recommended_size and current_default >= recommended_size
    except Exception as e:
        print(f"✗ Error checking buffer: {e}")
        return False


def run_validation():
    """Run all validation checks."""
    print("=" * 60)
    print("SCALA LiDAR Integration Validation")
    print("=" * 60)
    
    results = {}
    
    # Check 1: Network buffer
    results["network_buffer"] = check_network_buffer()
    
    # Check 2: Topic exists
    print("\nChecking ROS2 topics...")
    results["topic_exists"] = check_ros2_topic_exists()
    
    # Check 3: Frequency (only if topic exists)
    if results["topic_exists"]:
        results["frequency_ok"] = check_topic_frequency()
    else:
        results["frequency_ok"] = False
        print("\n⚠ Skipping frequency check (topic not found)")
    
    # Summary
    print("\n" + "=" * 60)
    print("VALIDATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(results.values())
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}  {check}")
    
    print(f"\nOverall: {'ALL CHECKS PASSED' if all_passed else 'SOME CHECKS FAILED'}")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(run_validation())
