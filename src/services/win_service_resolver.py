"""
Windows Service Resolver - Resolves Windows service names for service host processes.

Maps PIDs to their actual Windows service display names (e.g., "DNS Client", "DHCP Client")
so that generic host processes like svchost.exe can be identified.
"""

import platform
from typing import Dict, List, Optional


class WinServiceResolver:
    """Resolves Windows service display names for a given PID.

    On non-Windows platforms, all methods are safe no-ops that return empty results.
    """

    def __init__(self):
        self._pid_to_services: Dict[int, List[str]] = {}
        self._is_windows = platform.system().lower() == "windows"

    def build_pid_service_map(self) -> None:
        """Build a mapping of PID -> list of service display names.

        Should be called once per scan cycle before resolving individual PIDs.
        Uses psutil.win_service_iter() to iterate all Windows services efficiently.
        On non-Windows platforms, this is a no-op.
        """
        self._pid_to_services = {}

        if not self._is_windows:
            return

        try:
            import psutil
            for service in psutil.win_service_iter():
                try:
                    info = service.as_dict()
                    pid = info.get("pid", 0)
                    if pid and pid > 0:
                        display_name = info.get("display_name", "") or info.get("name", "")
                        if display_name:
                            if pid not in self._pid_to_services:
                                self._pid_to_services[pid] = []
                            self._pid_to_services[pid].append(display_name)
                except Exception:
                    continue
        except Exception:
            self._build_from_tasklist()

    def _build_from_tasklist(self) -> None:
        """Fallback: parse `tasklist /svc` output to build PID->service mapping."""
        try:
            import subprocess
            import csv
            import io

            result = subprocess.run(
                ["tasklist", "/svc", "/fo", "csv", "/nh"],
                capture_output=True, text=True, timeout=10,
                creationflags=0x08000000,  # CREATE_NO_WINDOW
            )
            if result.returncode != 0:
                return

            reader = csv.reader(io.StringIO(result.stdout))
            for row in reader:
                if len(row) >= 3:
                    try:
                        pid = int(row[1].strip())
                    except ValueError:
                        continue
                    services_str = row[2].strip()
                    if services_str and services_str.lower() != "n/a":
                        service_names = [s.strip() for s in services_str.split(",")]
                        if pid not in self._pid_to_services:
                            self._pid_to_services[pid] = []
                        self._pid_to_services[pid].extend(service_names)
        except Exception:
            pass

    def get_services_for_pid(self, pid: int) -> List[str]:
        """Get list of Windows service display names for a given PID.

        Args:
            pid: Process ID to look up

        Returns:
            List of service display names, or empty list if none found
        """
        if not pid or not self._is_windows:
            return []
        return self._pid_to_services.get(pid, [])

    def format_process_display(self, process_name: str, pid: int, max_services: int = 2) -> str:
        """Format a process name with its service names for display.

        Args:
            process_name: Original process name (e.g., "svchost.exe")
            pid: Process ID
            max_services: Maximum number of service names to show inline

        Returns:
            Formatted string like "svchost.exe [DNS Client, DHCP Client]"
            or just the process_name if no services are found
        """
        services = self.get_services_for_pid(pid)
        if not services:
            return process_name

        if len(services) <= max_services:
            return f"{process_name} [{', '.join(services)}]"
        else:
            shown = ", ".join(services[:max_services])
            remaining = len(services) - max_services
            return f"{process_name} [{shown}, +{remaining} more]"
