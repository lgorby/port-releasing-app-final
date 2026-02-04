"""
Platform Utilities - Cross-platform helpers.
"""

import platform
import os
import ctypes
from typing import Optional


def get_platform() -> str:
    """
    Get the current operating system.

    Returns:
        "windows", "macos", or "linux"
    """
    system = platform.system().lower()

    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    else:
        return "linux"


def is_admin() -> bool:
    """
    Check if the application is running with administrator/root privileges.

    Returns:
        True if running as admin/root, False otherwise
    """
    os_type = get_platform()

    if os_type == "windows":
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False
    else:
        return os.geteuid() == 0


def get_kill_command(pid: int, force: bool = False) -> str:
    """
    Get the appropriate kill command for the current platform.

    Args:
        pid: Process ID to kill
        force: Whether to use force kill

    Returns:
        Kill command string
    """
    os_type = get_platform()

    if os_type == "windows":
        if force:
            return f"taskkill /F /PID {pid}"
        return f"taskkill /PID {pid}"
    else:
        if force:
            return f"kill -9 {pid}"
        return f"kill {pid}"


def get_kill_by_port_command(port: int, protocol: str = "tcp") -> str:
    """
    Get command to kill process using a specific port.

    Args:
        port: Port number
        protocol: "tcp" or "udp"

    Returns:
        Command string
    """
    os_type = get_platform()

    if os_type == "windows":
        return f'FOR /F "tokens=5" %a IN (\'netstat -aon ^| find ":{port}"\') DO taskkill /F /PID %a'
    elif os_type == "macos":
        return f"lsof -ti :{port} | xargs kill -9"
    else:
        return f"fuser -k {port}/{protocol}"


def get_list_ports_command() -> str:
    """
    Get command to list all ports.

    Returns:
        Command string
    """
    os_type = get_platform()

    if os_type == "windows":
        return "netstat -ano"
    else:
        return "netstat -tulpn"


def get_port_info_command(port: int) -> str:
    """
    Get command to get info about a specific port.

    Args:
        port: Port number

    Returns:
        Command string
    """
    os_type = get_platform()

    if os_type == "windows":
        return f'netstat -ano | find ":{port}"'
    elif os_type == "macos":
        return f"lsof -i :{port}"
    else:
        return f"ss -tulpn | grep :{port}"


def request_admin() -> bool:
    """
    Request administrator privileges (Windows only).

    On Windows, this will prompt for UAC elevation.
    On Unix systems, this returns False (user should run with sudo).

    Returns:
        True if elevation was successful, False otherwise
    """
    os_type = get_platform()

    if os_type == "windows":
        try:
            import sys
            ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                sys.executable,
                " ".join(sys.argv),
                None,
                1
            )
            return True
        except Exception:
            return False
    else:
        return False
