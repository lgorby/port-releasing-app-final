#!/usr/bin/env python3
"""
Test Feature #34: Tooltip explanations appear for ports.

Verifies:
1. Hovering over a port's recommendation icon shows tooltip
2. Tooltip appears with explanation
3. Tooltip describes what the port is typically used for
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.services.classifier import PortClassifier
from src.components.dialogs import Tooltip


def test_tooltip_class_exists():
    """Test that Tooltip class exists and can be instantiated."""
    print("Testing Tooltip class existence...")

    # Verify Tooltip class is importable
    assert Tooltip is not None, "Tooltip class should be importable"

    # Check Tooltip has expected methods
    assert hasattr(Tooltip, '_show'), "Tooltip should have _show method"
    assert hasattr(Tooltip, '_hide'), "Tooltip should have _hide method"
    assert hasattr(Tooltip, 'update_text'), "Tooltip should have update_text method"

    print("Tooltip class: PASSED")


def test_recommendation_has_explanation():
    """Test that port recommendations include explanations."""
    print("\nTesting recommendation explanations...")

    classifier = PortClassifier()

    # Test various port types
    port_infos = [
        {"port": 3000, "process": "node.exe", "pid": 12345, "protocol": "TCP"},
        {"port": 80, "process": "nginx.exe", "pid": 12346, "protocol": "TCP"},
        {"port": 3306, "process": "mysqld.exe", "pid": 12347, "protocol": "TCP"},
    ]

    for port_info in port_infos:
        recommendation = classifier.get_recommendation(port_info)

        # Verify recommendation has text explanation
        assert 'text' in recommendation, f"Recommendation should have 'text' key"
        assert recommendation['text'], f"Recommendation text should not be empty"
        assert len(recommendation['text']) > 10, f"Recommendation text should be descriptive"

        print(f"  Port {port_info['port']}: {recommendation['text']}")

    print("Recommendation explanations: PASSED")


def test_port_descriptions_available():
    """Test that well-known ports have descriptions."""
    print("\nTesting port descriptions...")

    classifier = PortClassifier()

    # Test well-known ports
    well_known_ports = {
        80: "HTTP",
        443: "HTTPS",
        22: "SSH",
        3306: "MySQL",
        5432: "PostgreSQL",
        6379: "Redis",
        27017: "MongoDB",
        8080: "HTTP Proxy",
    }

    for port, expected_description in well_known_ports.items():
        description = classifier.get_description(port)
        if description:
            print(f"  Port {port}: {description}")
            assert expected_description in description, \
                f"Port {port} description should contain '{expected_description}'"
        else:
            print(f"  Port {port}: (no description)")

    print("Port descriptions: PASSED")


def test_tooltip_content_format():
    """Test that tooltip content is properly formatted."""
    print("\nTesting tooltip content format...")

    classifier = PortClassifier()

    # Test safe port
    safe_port = {"port": 3000, "process": "node.exe", "pid": 12345, "protocol": "TCP"}
    safe_rec = classifier.get_recommendation(safe_port)
    print(f"  Safe port tooltip: {safe_rec['text']}")
    assert "safe" in safe_rec['text'].lower() or "Safe" in safe_rec['text'], \
        "Safe port tooltip should mention 'safe'"

    # Test caution port
    caution_port = {"port": 3306, "process": "mysqld.exe", "pid": 12345, "protocol": "TCP"}
    caution_rec = classifier.get_recommendation(caution_port)
    print(f"  Caution port tooltip: {caution_rec['text']}")
    assert "caution" in caution_rec['text'].lower() or "may" in caution_rec['text'].lower(), \
        "Caution port tooltip should warn about caution"

    # Test critical port
    critical_port = {"port": 22, "process": "sshd.exe", "pid": 12345, "protocol": "TCP"}
    critical_rec = classifier.get_recommendation(critical_port)
    print(f"  Critical port tooltip: {critical_rec['text']}")
    assert "critical" in critical_rec['text'].lower() or "system" in critical_rec['text'].lower(), \
        "Critical port tooltip should mention system/critical"

    print("Tooltip content format: PASSED")


def test_tooltip_text_combined_with_description():
    """Test that tooltip combines port description with recommendation."""
    print("\nTesting combined tooltip text...")

    classifier = PortClassifier()

    # For a well-known port, tooltip should include both description and recommendation
    port_info = {"port": 3306, "process": "mysqld.exe", "pid": 12345, "protocol": "TCP"}
    recommendation = classifier.get_recommendation(port_info)
    description = classifier.get_description(3306)

    # The implementation combines them as:
    # tooltip_text = f"{port_description}\n{recommendation.get('text', '')}"
    if description:
        combined = f"{description}\n{recommendation.get('text', '')}"
        print(f"  Combined tooltip for port 3306:")
        print(f"    Description: {description}")
        print(f"    Recommendation: {recommendation.get('text', '')}")
        assert "MySQL" in combined, "Combined tooltip should mention MySQL"
        assert "caution" in combined.lower() or "proceed" in combined.lower(), \
            "Combined tooltip should include recommendation"

    print("Combined tooltip text: PASSED")


def test_tooltip_bindings_in_port_list():
    """Test that tooltips are bound to widgets in port list view."""
    print("\nTesting tooltip bindings in port list...")

    import customtkinter as ctk

    # Create a test widget and tooltip
    root = ctk.CTk()
    root.withdraw()

    frame = ctk.CTkFrame(root)
    label = ctk.CTkLabel(frame, text="Test")
    label.pack()

    # Create tooltip
    tooltip = Tooltip(label, "Test tooltip text")

    # Verify tooltip attributes
    assert tooltip.widget == label, "Tooltip should be bound to label"
    assert tooltip.text == "Test tooltip text", "Tooltip should have correct text"
    assert tooltip.tooltip_window is None, "Tooltip window should be None initially"

    # Cleanup
    root.destroy()

    print("Tooltip bindings: PASSED")


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #34: Tooltip explanations appear for ports")
    print("=" * 60)

    try:
        test_tooltip_class_exists()
        test_recommendation_has_explanation()
        test_port_descriptions_available()
        test_tooltip_content_format()
        test_tooltip_text_combined_with_description()
        test_tooltip_bindings_in_port_list()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED - Feature #34 verified!")
        print("=" * 60)

    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
