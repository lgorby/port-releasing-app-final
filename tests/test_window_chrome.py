"""The title bar's size rules: clamping and the maximise size."""

from src.components.window_chrome import clamp_size, maximised_size


def test_clamp_keeps_size_inside_limits():
    assert clamp_size(500, 300, (900, 600), (1465, 900)) == (900, 600)
    assert clamp_size(2000, 1200, (900, 600), (1465, 900)) == (1465, 900)
    assert clamp_size(1360, 800, (900, 600), (1465, 900)) == (1360, 800)


def test_maximise_uses_work_area_capped_by_max_size():
    # 2560x1392 screen with a 48 px taskbar: work area is 2560 wide, 1392 high
    assert maximised_size((0, 0, 2560, 1392), (1465, 900)) == (1465, 900)
    # a small screen: the work area is smaller than the maximum
    assert maximised_size((0, 0, 1280, 720), (1465, 900)) == (1280, 720)
