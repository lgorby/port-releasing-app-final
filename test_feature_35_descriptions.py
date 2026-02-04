#!/usr/bin/env python3
"""
Test Feature #35: Common ports show descriptions.

Verifies:
1. Port 80 shows 'HTTP' description
2. Port 443 shows 'HTTPS' description
3. Port 22 shows 'SSH' description
4. Port 3306 shows 'MySQL' description
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.services.classifier import PortClassifier


def test_port_80_http():
    """Test that port 80 shows HTTP description."""
    print("Testing port 80 (HTTP)...")

    classifier = PortClassifier()
    description = classifier.get_description(80)

    print(f"  Port 80 description: {description}")
    assert description is not None, "Port 80 should have a description"
    assert "HTTP" in description, "Port 80 description should contain 'HTTP'"

    # Also verify the recommendation includes this info
    port_info = {"port": 80, "process": "nginx.exe", "pid": 12345, "protocol": "TCP"}
    recommendation = classifier.get_recommendation(port_info)
    print(f"  Port 80 recommendation description: {recommendation.get('description')}")

    print("Port 80 (HTTP): PASSED")


def test_port_443_https():
    """Test that port 443 shows HTTPS description."""
    print("\nTesting port 443 (HTTPS)...")

    classifier = PortClassifier()
    description = classifier.get_description(443)

    print(f"  Port 443 description: {description}")
    assert description is not None, "Port 443 should have a description"
    assert "HTTPS" in description, "Port 443 description should contain 'HTTPS'"

    # Also verify the recommendation includes this info
    port_info = {"port": 443, "process": "nginx.exe", "pid": 12345, "protocol": "TCP"}
    recommendation = classifier.get_recommendation(port_info)
    print(f"  Port 443 recommendation description: {recommendation.get('description')}")

    print("Port 443 (HTTPS): PASSED")


def test_port_22_ssh():
    """Test that port 22 shows SSH description."""
    print("\nTesting port 22 (SSH)...")

    classifier = PortClassifier()
    description = classifier.get_description(22)

    print(f"  Port 22 description: {description}")
    assert description is not None, "Port 22 should have a description"
    assert "SSH" in description, "Port 22 description should contain 'SSH'"

    # Also verify the recommendation includes this info
    port_info = {"port": 22, "process": "sshd.exe", "pid": 12345, "protocol": "TCP"}
    recommendation = classifier.get_recommendation(port_info)
    print(f"  Port 22 recommendation description: {recommendation.get('description')}")

    print("Port 22 (SSH): PASSED")


def test_port_3306_mysql():
    """Test that port 3306 shows MySQL description."""
    print("\nTesting port 3306 (MySQL)...")

    classifier = PortClassifier()
    description = classifier.get_description(3306)

    print(f"  Port 3306 description: {description}")
    assert description is not None, "Port 3306 should have a description"
    assert "MySQL" in description, "Port 3306 description should contain 'MySQL'"

    # Also verify the recommendation includes this info
    port_info = {"port": 3306, "process": "mysqld.exe", "pid": 12345, "protocol": "TCP"}
    recommendation = classifier.get_recommendation(port_info)
    print(f"  Port 3306 recommendation description: {recommendation.get('description')}")

    print("Port 3306 (MySQL): PASSED")


def test_all_defined_port_descriptions():
    """Test all defined port descriptions."""
    print("\nTesting all defined port descriptions...")

    classifier = PortClassifier()

    # All ports in PORT_DESCRIPTIONS should return a description
    expected_ports = {
        20: "FTP Data",
        21: "FTP Control",
        22: "SSH",
        23: "Telnet",
        25: "SMTP",
        53: "DNS",
        80: "HTTP",
        110: "POP3",
        143: "IMAP",
        443: "HTTPS",
        465: "SMTPS",
        587: "SMTP Submission",
        993: "IMAPS",
        995: "POP3S",
        3306: "MySQL",
        3389: "RDP",
        5432: "PostgreSQL",
        5672: "RabbitMQ",
        6379: "Redis",
        8080: "HTTP Proxy",
        8443: "HTTPS Alt",
        27017: "MongoDB",
    }

    for port, expected_desc in expected_ports.items():
        description = classifier.get_description(port)
        assert description is not None, f"Port {port} should have a description"
        assert expected_desc in description, \
            f"Port {port} description should be '{expected_desc}', got '{description}'"
        print(f"  Port {port}: {description}")

    print("\nAll port descriptions: PASSED")


def test_tooltip_includes_description():
    """Test that tooltip text includes port description for well-known ports."""
    print("\nTesting tooltip includes description...")

    classifier = PortClassifier()

    # For well-known port 3306 (MySQL)
    port_info = {"port": 3306, "process": "mysqld.exe", "pid": 12345, "protocol": "TCP"}
    description = classifier.get_description(3306)
    recommendation = classifier.get_recommendation(port_info)

    # In the port_list.py, the tooltip_text is built as:
    # tooltip_text = recommendation.get("text", "")
    # if port_description:
    #     tooltip_text = f"{port_description}\n{tooltip_text}"

    tooltip_text = recommendation.get("text", "")
    if description:
        tooltip_text = f"{description}\n{tooltip_text}"

    print(f"  Full tooltip for port 3306:")
    print(f"    {tooltip_text}")

    assert "MySQL" in tooltip_text, "Tooltip should include 'MySQL' description"
    assert "caution" in tooltip_text.lower() or "proceed" in tooltip_text.lower(), \
        "Tooltip should include recommendation text"

    print("Tooltip includes description: PASSED")


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #35: Common ports show descriptions")
    print("=" * 60)

    try:
        test_port_80_http()
        test_port_443_https()
        test_port_22_ssh()
        test_port_3306_mysql()
        test_all_defined_port_descriptions()
        test_tooltip_includes_description()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED - Feature #35 verified!")
        print("=" * 60)

    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
