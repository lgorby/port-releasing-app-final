"""
Port Releaser Service - Releases ports using various methods.
"""

import subprocess
import platform
from typing import Optional, Tuple, List

from ..utils.platform import get_platform, is_admin


class PortReleaser:
    """Service for releasing network ports using various methods."""

    def __init__(self):
        """Initialize the port releaser."""
        self.os_type = get_platform()
        self.command_history: List[str] = []

    def release(
        self, pid: int, process_name: str = ""
    ) -> Tuple[bool, str, List[str]]:
        """
        Attempt to release a port by killing the process.

        Uses multiple methods with fallbacks:
        1. Primary: Standard kill
        2. Alternative 1: Graceful termination
        3. Alternative 2: Force kill
        4. Alternative 3: OS-specific aggressive method

        Args:
            pid: Process ID to kill
            process_name: Optional process name for alternative methods

        Returns:
            Tuple of (success, message, commands_tried)
        """
        commands_tried = []

        # Try primary method
        success, message, cmd = self._primary_kill(pid)
        commands_tried.append(cmd)
        if success:
            return True, message, commands_tried

        # Try alternative 1
        success, message, cmd = self._alternative_1(pid)
        commands_tried.append(cmd)
        if success:
            return True, message, commands_tried

        # Try alternative 2
        success, message, cmd = self._alternative_2(pid)
        commands_tried.append(cmd)
        if success:
            return True, message, commands_tried

        # Try alternative 3 (risky)
        if process_name:
            success, message, cmd = self._alternative_3(pid, process_name)
            commands_tried.append(cmd)
            if success:
                return True, message, commands_tried

        return False, "All release methods failed", commands_tried

    def _primary_kill(self, pid: int) -> Tuple[bool, str, str]:
        """Primary kill method."""
        if self.os_type == "windows":
            cmd = f"taskkill /PID {pid}"
        else:
            cmd = f"kill {pid}"

        return self._execute_command(cmd)

    def _alternative_1(self, pid: int) -> Tuple[bool, str, str]:
        """Alternative 1: Graceful termination."""
        if self.os_type == "windows":
            cmd = f"taskkill /F /PID {pid}"
        else:
            cmd = f"kill -15 {pid}"  # SIGTERM

        return self._execute_command(cmd)

    def _alternative_2(self, pid: int) -> Tuple[bool, str, str]:
        """Alternative 2: Force kill."""
        if self.os_type == "windows":
            cmd = f"taskkill /F /PID {pid}"
        else:
            cmd = f"kill -9 {pid}"  # SIGKILL

        return self._execute_command(cmd)

    def _alternative_3(
        self, pid: int, process_name: str
    ) -> Tuple[bool, str, str]:
        """Alternative 3: OS-specific aggressive method."""
        # Windows: stop only this one process. Never by image name (/IM), which would
        # also stop every other process with the same name (for example every svchost.exe).
        if self.os_type == "windows":
            cmd = f"taskkill /F /PID {pid}"
        else:
            # Try fuser as last resort
            cmd = f"fuser -k {pid}/tcp"

        return self._execute_command(cmd)

    def force_release(self, pid: int) -> Tuple[bool, str, str]:
        """
        Force release using the most aggressive method.

        Args:
            pid: Process ID to kill

        Returns:
            Tuple of (success, message, command_used)
        """
        if self.os_type == "windows":
            cmd = f"taskkill /F /PID {pid}"
        else:
            cmd = f"kill -9 {pid}"

        return self._execute_command(cmd)

    def _execute_command(self, cmd: str) -> Tuple[bool, str, str]:
        """
        Execute a shell command.

        Args:
            cmd: Command to execute

        Returns:
            Tuple of (success, message, command)
        """
        self.command_history.append(cmd)

        try:
            if self.os_type == "windows":
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
            else:
                result = subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )

            if result.returncode == 0:
                return True, "Process terminated successfully", cmd
            else:
                error = result.stderr or result.stdout or "Unknown error"
                return False, error.strip(), cmd

        except subprocess.TimeoutExpired:
            return False, "Command timed out", cmd
        except PermissionError:
            return False, "Permission denied. Try running as administrator.", cmd
        except Exception as e:
            return False, str(e), cmd

    def get_kill_command(self, pid: int) -> str:
        """
        Get the kill command for a PID without executing it.

        Args:
            pid: Process ID

        Returns:
            Kill command string
        """
        if self.os_type == "windows":
            return f"taskkill /PID {pid}"
        else:
            return f"kill {pid}"

    def verify_release(self, pid: int) -> bool:
        """
        Verify that a process has been terminated.

        Args:
            pid: Process ID to check

        Returns:
            True if process is no longer running
        """
        import psutil

        try:
            process = psutil.Process(pid)
            return not process.is_running()
        except psutil.NoSuchProcess:
            return True
        except Exception:
            return False
