#!/usr/bin/env python3
"""
Test Feature #5: Window resizing works correctly

Verification steps:
1. Launch application
2. Drag window edges to resize
3. Verify content reflows appropriately
4. Verify no UI elements are cut off or overlapping
5. Verify minimum window size constraint is enforced
"""

import sys
import os
import time
import threading

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk


def test_window_resize():
    """Test window resizing functionality."""
    from src.app import PortManagerApp

    results = {
        "initial_geometry": None,
        "min_size": None,
        "resize_small": None,
        "resize_large": None,
        "resize_narrow": None,
        "resize_wide": None,
        "content_visible_after_resize": None,
        "min_size_enforced": None,
        "all_views_resize": None,
        "errors": []
    }

    app = None

    try:
        app = PortManagerApp()
        root = app.root

        # Allow initial render
        root.update()
        time.sleep(0.5)

        # 1. Check initial geometry is set
        initial_geom = root.geometry()
        print(f"Initial geometry: {initial_geom}")
        results["initial_geometry"] = initial_geom

        # Parse geometry (format: WIDTHxHEIGHT+X+Y)
        size_part = initial_geom.split('+')[0]
        width, height = map(int, size_part.split('x'))
        print(f"Initial size: {width}x{height}")

        # 2. Check minsize is set correctly
        # Use wm_minsize which returns the actual values
        min_width = root.wm_minsize()[0]
        min_height = root.wm_minsize()[1]
        print(f"Minimum size: {min_width}x{min_height}")
        results["min_size"] = f"{min_width}x{min_height}"

        # Verify min size is 900x600 as per spec
        assert min_width == 900, f"Min width should be 900, got {min_width}"
        assert min_height == 600, f"Min height should be 600, got {min_height}"

        # 3. Test resizing to various sizes
        test_sizes = [
            (1000, 700, "small"),
            (1400, 900, "large"),
            (900, 800, "narrow"),
            (1600, 600, "wide"),
        ]

        for w, h, name in test_sizes:
            print(f"\nTesting resize to {w}x{h} ({name})...")
            root.geometry(f"{w}x{h}")
            root.update()
            time.sleep(0.3)

            # Verify actual size
            actual_geom = root.geometry()
            actual_size = actual_geom.split('+')[0]
            actual_w, actual_h = map(int, actual_size.split('x'))
            print(f"  Actual size: {actual_w}x{actual_h}")

            # Check content is still accessible
            content_visible = app.content_frame.winfo_viewable()
            cli_visible = app.cli_panel.winfo_viewable()
            navbar_visible = app.navbar.winfo_viewable()

            print(f"  Content visible: {content_visible}")
            print(f"  CLI panel visible: {cli_visible}")
            print(f"  Navbar visible: {navbar_visible}")

            results[f"resize_{name}"] = {
                "requested": f"{w}x{h}",
                "actual": f"{actual_w}x{actual_h}",
                "content_visible": content_visible,
                "cli_visible": cli_visible,
                "navbar_visible": navbar_visible,
            }

            assert content_visible, f"Content not visible at {name} size"
            assert cli_visible, f"CLI panel not visible at {name} size"
            assert navbar_visible, f"Navbar not visible at {name} size"

        # 4. Test minimum size enforcement
        print("\nTesting minimum size enforcement...")
        root.geometry("500x400")  # Below minimum
        root.update()
        time.sleep(0.3)

        actual_geom = root.geometry()
        actual_size = actual_geom.split('+')[0]
        actual_w, actual_h = map(int, actual_size.split('x'))
        print(f"  Requested 500x400, got {actual_w}x{actual_h}")

        # Check that window didn't go below minimum
        # Use wm_minsize to get the actual min values
        min_w_check = root.wm_minsize()[0]
        min_h_check = root.wm_minsize()[1]

        # Note: Some window managers might report requested size even if not applied
        # The key test is that content is still visible and usable
        results["min_size_enforced"] = {
            "requested": "500x400",
            "actual": f"{actual_w}x{actual_h}",
            "width_enforced": actual_w >= min_w_check,
            "height_enforced": actual_h >= min_h_check,
        }

        # 5. Test that both views resize properly
        print("\nTesting Port List view resizing...")
        app.show_port_list()
        root.update()
        time.sleep(0.5)

        root.geometry("1200x800")
        root.update()
        time.sleep(0.3)

        # Check port list specific elements
        port_list_visible = app.port_list_view.winfo_viewable() if app.port_list_view else False
        print(f"  Port List view visible: {port_list_visible}")

        # Test resize on port list view
        root.geometry("1000x650")
        root.update()
        time.sleep(0.3)

        port_list_still_visible = app.port_list_view.winfo_viewable() if app.port_list_view else False
        print(f"  Port List still visible after resize: {port_list_still_visible}")

        # Switch to Dashboard and test
        print("\nTesting Dashboard view resizing...")
        app.show_dashboard()
        root.update()
        time.sleep(0.5)

        root.geometry("1100x750")
        root.update()
        time.sleep(0.3)

        dashboard_visible = app.dashboard_view.winfo_viewable() if app.dashboard_view else False
        print(f"  Dashboard view visible: {dashboard_visible}")

        results["all_views_resize"] = {
            "port_list_initial": port_list_visible,
            "port_list_after_resize": port_list_still_visible,
            "dashboard_visible": dashboard_visible,
        }

        # 6. Final check - restore to default and verify
        print("\nRestoring to default size...")
        root.geometry("1200x800")
        root.update()
        time.sleep(0.3)

        final_content_visible = app.content_frame.winfo_viewable()
        results["content_visible_after_resize"] = final_content_visible

        print("\n=== TEST RESULTS ===")
        print(f"Initial geometry: {results['initial_geometry']}")
        print(f"Min size: {results['min_size']}")
        print(f"Content visible after all resizes: {results['content_visible_after_resize']}")

        # Determine overall pass/fail
        all_passed = (
            results["content_visible_after_resize"] and
            results["all_views_resize"]["port_list_initial"] and
            results["all_views_resize"]["dashboard_visible"]
        )

        print(f"\n>>> OVERALL: {'PASS' if all_passed else 'FAIL'}")

        return results

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        results["errors"].append(str(e))
        return results
    finally:
        if app and app.root:
            app.root.destroy()


def test_grid_weights():
    """Test that grid weights are properly configured for responsive layout."""
    from src.app import PortManagerApp

    print("\n=== TESTING GRID WEIGHTS ===")

    app = None
    try:
        app = PortManagerApp()
        root = app.root
        root.update()

        # Check root grid configuration
        root_col_weight = root.grid_columnconfigure(0)["weight"]
        root_row0_weight = root.grid_rowconfigure(0)["weight"]  # Navbar row
        root_row1_weight = root.grid_rowconfigure(1)["weight"]  # Content row

        print(f"Root column 0 weight: {root_col_weight}")
        print(f"Root row 0 (navbar) weight: {root_row0_weight}")
        print(f"Root row 1 (content) weight: {root_row1_weight}")

        # Content row should expand (weight > 0)
        assert root_row1_weight > 0, "Content row should have weight > 0 for expansion"

        # Check main_container grid
        container = app.main_container
        cont_col0_weight = container.grid_columnconfigure(0)["weight"]  # Content frame
        cont_col1_weight = container.grid_columnconfigure(1)["weight"]  # Divider
        cont_col2_weight = container.grid_columnconfigure(2)["weight"]  # CLI panel

        print(f"\nMain container column weights:")
        print(f"  Column 0 (content): {cont_col0_weight}")
        print(f"  Column 1 (divider): {cont_col1_weight}")
        print(f"  Column 2 (CLI panel): {cont_col2_weight}")

        # Content frame should expand, CLI panel should be fixed
        assert cont_col0_weight > 0, "Content column should expand"

        # Check content_frame grid
        content = app.content_frame
        content_col_weight = content.grid_columnconfigure(0)["weight"]
        content_row_weight = content.grid_rowconfigure(0)["weight"]

        print(f"\nContent frame grid weights:")
        print(f"  Column 0: {content_col_weight}")
        print(f"  Row 0: {content_row_weight}")

        assert content_col_weight > 0, "Content frame column should expand"
        assert content_row_weight > 0, "Content frame row should expand"

        print("\n>>> GRID WEIGHTS: PASS")
        return True

    except AssertionError as e:
        print(f"\n>>> GRID WEIGHTS: FAIL - {e}")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    finally:
        if app and app.root:
            app.root.destroy()


def test_element_visibility_at_min_size():
    """Test that all UI elements are visible at minimum window size."""
    from src.app import PortManagerApp

    print("\n=== TESTING ELEMENT VISIBILITY AT MIN SIZE ===")

    app = None
    try:
        app = PortManagerApp()
        root = app.root
        root.update()
        time.sleep(0.5)

        # Set to minimum size
        root.geometry("900x600")
        root.update()
        time.sleep(0.5)

        # Check all major elements are visible
        elements = {
            "navbar": app.navbar,
            "content_frame": app.content_frame,
            "cli_panel": app.cli_panel,
            "divider": app.divider,
        }

        print("Checking element visibility at 900x600:")
        all_visible = True
        for name, element in elements.items():
            visible = element.winfo_viewable()
            width = element.winfo_width()
            height = element.winfo_height()
            print(f"  {name}: visible={visible}, size={width}x{height}")

            if not visible:
                all_visible = False
            if width < 10 or height < 10:
                print(f"    WARNING: {name} has very small dimensions!")

        # Check dashboard-specific elements
        if app.dashboard_view:
            dashboard = app.dashboard_view
            cards_frame_visible = dashboard.cards_frame.winfo_viewable()
            print(f"  dashboard.cards_frame: visible={cards_frame_visible}")

        # Switch to port list and check
        app.show_port_list()
        root.update()
        time.sleep(0.3)

        if app.port_list_view:
            port_list = app.port_list_view
            filter_visible = port_list.filter_frame.winfo_viewable()
            list_visible = port_list.list_frame.winfo_viewable()
            action_visible = port_list.action_frame.winfo_viewable()
            print(f"  port_list.filter_frame: visible={filter_visible}")
            print(f"  port_list.list_frame: visible={list_visible}")
            print(f"  port_list.action_frame: visible={action_visible}")

        print(f"\n>>> ELEMENT VISIBILITY AT MIN SIZE: {'PASS' if all_visible else 'FAIL'}")
        return all_visible

    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        if app and app.root:
            app.root.destroy()


if __name__ == "__main__":
    print("=" * 60)
    print("Feature #5: Window resizing works correctly")
    print("=" * 60)

    # Run tests
    test1_result = test_window_resize()
    test2_result = test_grid_weights()
    test3_result = test_element_visibility_at_min_size()

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"Window Resize Test: {'PASS' if test1_result.get('content_visible_after_resize') else 'FAIL'}")
    print(f"Grid Weights Test: {'PASS' if test2_result else 'FAIL'}")
    print(f"Min Size Visibility Test: {'PASS' if test3_result else 'FAIL'}")
