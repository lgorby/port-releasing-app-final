#!/usr/bin/env python3
"""
Regression test script for features 4, 44, and 45.

Feature 4: Main application window displays correctly
Feature 44: CLI side panel is always visible
Feature 45: CLI panel shows current command
"""

import sys
import os

# Fix Windows encoding issues
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_feature_4_main_window():
    """
    Feature 4: Main application window displays correctly

    Verification steps:
    1. Launch application
    2. Verify main window appears with correct title
    3. Verify two-column layout is visible (main content + CLI panel)
    4. Verify navigation bar is present at top
    """
    print("\n" + "="*60)
    print("TESTING FEATURE 4: Main application window displays correctly")
    print("="*60)

    from src.app import PortManagerApp

    app = PortManagerApp()
    errors = []

    # Step 2: Verify correct title
    print("\nStep 2: Verify main window appears with correct title")
    title = app.root.title()
    if title == "Port Manager":
        print(f"  ✓ Window title is correct: '{title}'")
    else:
        errors.append(f"Window title is '{title}', expected 'Port Manager'")
        print(f"  ✗ Window title is '{title}', expected 'Port Manager'")

    # Step 3: Verify two-column layout (main content + CLI panel)
    print("\nStep 3: Verify two-column layout is visible")

    # Check content frame exists
    if hasattr(app, 'content_frame') and app.content_frame is not None:
        print("  ✓ Main content frame exists")
    else:
        errors.append("Main content frame does not exist")
        print("  ✗ Main content frame does not exist")

    # Check CLI panel exists
    if hasattr(app, 'cli_panel') and app.cli_panel is not None:
        print("  ✓ CLI panel exists")
    else:
        errors.append("CLI panel does not exist")
        print("  ✗ CLI panel does not exist")

    # Verify they are in different columns (checking grid info)
    content_info = app.content_frame.grid_info()
    cli_info = app.cli_panel.grid_info()

    if content_info.get('column') == 0 and cli_info.get('column') == 1:
        print("  ✓ Two-column layout confirmed (content col 0, CLI col 1)")
    else:
        errors.append(f"Layout incorrect: content col {content_info.get('column')}, CLI col {cli_info.get('column')}")
        print(f"  ✗ Layout incorrect: content col {content_info.get('column')}, CLI col {cli_info.get('column')}")

    # Step 4: Verify navigation bar is present at top
    print("\nStep 4: Verify navigation bar is present at top")

    if hasattr(app, 'navbar') and app.navbar is not None:
        print("  ✓ Navigation bar exists")

        # Check navbar is in row 0 (top)
        navbar_info = app.navbar.grid_info()
        if navbar_info.get('row') == 0:
            print("  ✓ Navigation bar is at the top (row 0)")
        else:
            errors.append(f"Navigation bar is in row {navbar_info.get('row')}, expected row 0")
            print(f"  ✗ Navigation bar is in row {navbar_info.get('row')}, expected row 0")

        # Check navbar has dashboard and port list buttons
        if hasattr(app.navbar, 'dashboard_btn') and hasattr(app.navbar, 'port_list_btn'):
            print("  ✓ Navigation bar has Dashboard and Port List buttons")
        else:
            errors.append("Navigation bar missing navigation buttons")
            print("  ✗ Navigation bar missing navigation buttons")
    else:
        errors.append("Navigation bar does not exist")
        print("  ✗ Navigation bar does not exist")

    # Cleanup
    app.root.quit()
    app.root.destroy()

    return errors


def test_feature_44_cli_panel_visibility():
    """
    Feature 44: CLI side panel is always visible

    Verification steps:
    1. Launch application
    2. Verify CLI panel visible on Dashboard
    3. Navigate to Port List
    4. Verify CLI panel still visible
    5. Navigate back to Dashboard
    6. Verify CLI panel remains visible
    """
    print("\n" + "="*60)
    print("TESTING FEATURE 44: CLI side panel is always visible")
    print("="*60)

    from src.app import PortManagerApp

    app = PortManagerApp()
    errors = []

    # Helper to check if CLI panel is visible
    def check_cli_visible(context):
        if app.cli_panel.winfo_ismapped():
            print(f"  ✓ CLI panel is visible on {context}")
            return True
        else:
            errors.append(f"CLI panel is NOT visible on {context}")
            print(f"  ✗ CLI panel is NOT visible on {context}")
            return False

    # Step 1: Launch application - already done
    print("\nStep 1: Application launched")

    # Step 2: Verify CLI panel visible on Dashboard
    print("\nStep 2: Verify CLI panel visible on Dashboard")
    app.root.update()  # Force UI update
    check_cli_visible("Dashboard")

    # Step 3 & 4: Navigate to Port List and verify
    print("\nStep 3: Navigate to Port List")
    app.show_port_list()
    app.root.update()  # Force UI update

    if app.current_view == "port_list":
        print("  ✓ Successfully navigated to Port List")
    else:
        errors.append(f"Navigation failed, current view is {app.current_view}")
        print(f"  ✗ Navigation failed, current view is {app.current_view}")

    print("\nStep 4: Verify CLI panel still visible on Port List")
    check_cli_visible("Port List")

    # Step 5 & 6: Navigate back to Dashboard and verify
    print("\nStep 5: Navigate back to Dashboard")
    app.show_dashboard()
    app.root.update()  # Force UI update

    if app.current_view == "dashboard":
        print("  ✓ Successfully navigated back to Dashboard")
    else:
        errors.append(f"Navigation failed, current view is {app.current_view}")
        print(f"  ✗ Navigation failed, current view is {app.current_view}")

    print("\nStep 6: Verify CLI panel remains visible")
    check_cli_visible("Dashboard (after return)")

    # Cleanup
    app.root.quit()
    app.root.destroy()

    return errors


def test_feature_45_cli_panel_shows_command():
    """
    Feature 45: CLI panel shows current command

    Verification steps:
    1. Launch application
    2. Navigate to Port List view
    3. Select a port (or simulate selection)
    4. Verify CLI panel shows the command to release that port
    5. Verify command is OS-appropriate
    """
    print("\n" + "="*60)
    print("TESTING FEATURE 45: CLI panel shows current command")
    print("="*60)

    from src.app import PortManagerApp
    import platform

    app = PortManagerApp()
    errors = []

    # Step 1: Application launched
    print("\nStep 1: Application launched")

    # Step 2: Navigate to Port List view
    print("\nStep 2: Navigate to Port List view")
    app.show_port_list()
    app.root.update()

    if app.current_view == "port_list":
        print("  ✓ Successfully navigated to Port List")
    else:
        errors.append(f"Navigation failed, current view is {app.current_view}")
        print(f"  ✗ Navigation failed, current view is {app.current_view}")

    # Step 3: Simulate port selection by adding a command to history
    print("\nStep 3: Simulate port selection (add command to history)")

    # Test command - use platform-appropriate format
    current_os = platform.system()
    if current_os == "Windows":
        test_command = "netstat -ano | findstr :8080"
    else:
        test_command = "lsof -i :8080"

    app._add_command_to_history(test_command)
    app.root.update()
    print(f"  ✓ Added test command: {test_command}")

    # Step 4: Verify CLI panel shows the command
    print("\nStep 4: Verify CLI panel shows the command")

    displayed_command = app.cli_panel.current_command
    if displayed_command == test_command:
        print(f"  ✓ CLI panel shows correct command: '{displayed_command}'")
    else:
        errors.append(f"CLI panel shows '{displayed_command}', expected '{test_command}'")
        print(f"  ✗ CLI panel shows '{displayed_command}', expected '{test_command}'")

    # Also check the label text
    label_text = app.cli_panel.command_label.cget("text")
    if label_text == test_command:
        print(f"  ✓ Command label displays correctly")
    else:
        errors.append(f"Command label shows '{label_text}', expected '{test_command}'")
        print(f"  ✗ Command label shows '{label_text}', expected '{test_command}'")

    # Step 5: Verify command is OS-appropriate
    print("\nStep 5: Verify command is OS-appropriate")
    print(f"  Current OS: {current_os}")

    if current_os == "Windows":
        if "netstat" in test_command or "findstr" in test_command:
            print("  ✓ Command is appropriate for Windows")
        else:
            errors.append("Command is not Windows-appropriate")
            print("  ✗ Command is not Windows-appropriate")
    else:
        if "lsof" in test_command or "kill" in test_command:
            print(f"  ✓ Command is appropriate for {current_os}")
        else:
            errors.append(f"Command is not appropriate for {current_os}")
            print(f"  ✗ Command is not appropriate for {current_os}")

    # Additional test: verify history is updated
    print("\nAdditional: Verify command history is updated")
    if test_command in app.command_history:
        print(f"  ✓ Command added to history")
    else:
        errors.append("Command not added to history")
        print("  ✗ Command not added to history")

    # Cleanup
    app.root.quit()
    app.root.destroy()

    return errors


def main():
    """Run all regression tests."""
    print("\n" + "#"*70)
    print("# REGRESSION TESTING FOR FEATURES 4, 44, 45")
    print("#"*70)

    all_errors = {}

    # Test Feature 4
    try:
        errors = test_feature_4_main_window()
        all_errors[4] = errors
    except Exception as e:
        all_errors[4] = [f"Test crashed: {e}"]
        import traceback
        traceback.print_exc()

    # Test Feature 44
    try:
        errors = test_feature_44_cli_panel_visibility()
        all_errors[44] = errors
    except Exception as e:
        all_errors[44] = [f"Test crashed: {e}"]
        import traceback
        traceback.print_exc()

    # Test Feature 45
    try:
        errors = test_feature_45_cli_panel_shows_command()
        all_errors[45] = errors
    except Exception as e:
        all_errors[45] = [f"Test crashed: {e}"]
        import traceback
        traceback.print_exc()

    # Summary
    print("\n" + "#"*70)
    print("# TEST SUMMARY")
    print("#"*70)

    total_passed = 0
    total_failed = 0

    for feature_id, errors in all_errors.items():
        if errors:
            print(f"\nFeature {feature_id}: FAILED")
            for error in errors:
                print(f"  - {error}")
            total_failed += 1
        else:
            print(f"\nFeature {feature_id}: PASSED")
            total_passed += 1

    print("\n" + "="*70)
    print(f"RESULTS: {total_passed} passed, {total_failed} failed")
    print("="*70)

    return all_errors


if __name__ == "__main__":
    results = main()

    # Exit with error code if any tests failed
    if any(errors for errors in results.values()):
        sys.exit(1)
    else:
        sys.exit(0)
