"""
Port Scanner Service - Scans system for active network ports.
"""

import psutil
import time
from datetime import datetime
from typing import List, Dict, Any, Tuple


class PortScanError(Exception):
    """Exception raised when port scanning fails."""

    def __init__(self, message: str, original_error: Exception = None):
        self.message = message
        self.original_error = original_error
        super().__init__(self.message)


class PortScanner:
    """Service for scanning active network ports on the system."""

    # Class-level cache for first-seen times (shared across instances)
    _first_seen_times: Dict[Tuple[int, str, int], float] = {}

    def __init__(self):
        """Initialize the port scanner."""
        pass

    def scan(self, raise_errors: bool = False) -> List[Dict[str, Any]]:
        """
        Scan for all active network ports.

        Args:
            raise_errors: If True, raises PortScanError on failures instead of silent handling

        Returns:
            List of dictionaries containing port information:
            - port: Port number
            - protocol: TCP or UDP
            - process: Process name
            - pid: Process ID
            - status: Connection status

        Raises:
            PortScanError: If raise_errors is True and scanning fails
        """
        ports = []
        self.last_error = None

        try:
            # Get all network connections
            connections = psutil.net_connections(kind='all')

            for conn in connections:
                # Skip connections without local address
                if not conn.laddr:
                    continue

                pid = conn.pid or 0
                protocol = self._get_protocol(conn.type)
                port_num = conn.laddr.port

                # Track first-seen time for this port/protocol/pid combination
                port_key = (port_num, protocol, pid)
                current_time = time.time()
                if port_key not in PortScanner._first_seen_times:
                    PortScanner._first_seen_times[port_key] = current_time

                first_seen = PortScanner._first_seen_times[port_key]

                port_info = {
                    "port": port_num,
                    "protocol": protocol,
                    "process": self._get_process_name(pid),
                    "process_path": self._get_process_path(pid),  # Full executable path
                    "pid": pid,
                    "status": conn.status if hasattr(conn, 'status') else "UNKNOWN",
                    "local_address": f"{conn.laddr.ip}:{conn.laddr.port}",
                    "ip": conn.laddr.ip,  # Just the IP for filtering
                    "first_seen": first_seen,  # Timestamp when first detected
                    "first_seen_datetime": datetime.fromtimestamp(first_seen),  # Human-readable
                }

                # Add remote address if available
                if conn.raddr:
                    port_info["remote_address"] = f"{conn.raddr.ip}:{conn.raddr.port}"

                ports.append(port_info)

        except psutil.AccessDenied as e:
            # Handle permission issues
            self.last_error = PortScanError("Permission denied: Unable to access network connections", e)
            if raise_errors:
                raise self.last_error
        except OSError as e:
            # Handle network-related OS errors
            self.last_error = PortScanError(f"Network error: {str(e)}", e)
            if raise_errors:
                raise self.last_error
        except Exception as e:
            # Handle other errors
            self.last_error = PortScanError(f"Scan error: {str(e)}", e)
            if raise_errors:
                raise self.last_error

        # Track conflicts and TIME_WAIT states
        port_processes = {}  # (port, protocol) -> list of (pid, process, status)
        for port in ports:
            key = (port["port"], port["protocol"])
            if key not in port_processes:
                port_processes[key] = []
            port_processes[key].append({
                "pid": port["pid"],
                "process": port["process"],
                "status": port["status"],
                "ip": port.get("ip", ""),
            })

        # Remove duplicates based on port and protocol, but add conflict info
        seen = set()
        unique_ports = []
        for port in ports:
            key = (port["port"], port["protocol"])
            if key not in seen:
                seen.add(key)

                # Add conflict information
                port_entries = port_processes[key]
                unique_pids = set(e["pid"] for e in port_entries if e["pid"])
                unique_processes = set(e["process"] for e in port_entries if e["process"] != "Unknown")

                # Detect conflicts: multiple PIDs using same port
                has_conflict = len(unique_pids) > 1

                # Detect TIME_WAIT or other problematic states
                states = [e["status"] for e in port_entries]
                has_time_wait = any(s in ("TIME_WAIT", "CLOSE_WAIT", "FIN_WAIT1", "FIN_WAIT2") for s in states)

                port["has_conflict"] = has_conflict
                port["conflict_processes"] = list(unique_processes) if has_conflict else []
                port["conflict_pids"] = list(unique_pids) if has_conflict else []
                port["has_time_wait"] = has_time_wait
                port["socket_states"] = list(set(states))

                unique_ports.append(port)

        # Sort by port number
        unique_ports.sort(key=lambda x: x["port"])

        return unique_ports

    def scan_with_error(self) -> Tuple[List[Dict[str, Any]], PortScanError]:
        """
        Scan for all active ports, returning both results and any error.

        Returns:
            Tuple of (ports list, error or None)
        """
        self.last_error = None
        ports = self.scan(raise_errors=False)
        return ports, self.last_error

    def _get_protocol(self, socket_type) -> str:
        """Get protocol name from socket type."""
        import socket

        if socket_type == socket.SOCK_STREAM:
            return "TCP"
        elif socket_type == socket.SOCK_DGRAM:
            return "UDP"
        else:
            return "OTHER"

    def _get_process_name(self, pid: int) -> str:
        """Get process name from PID."""
        if not pid:
            return "Unknown"

        try:
            process = psutil.Process(pid)
            return process.name()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return "Unknown"

    def _get_process_path(self, pid: int) -> str:
        """Get full executable path from PID."""
        if not pid:
            return ""

        try:
            process = psutil.Process(pid)
            # exe() returns the full path to the executable
            path = process.exe()
            return path if path else ""
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            return ""

    def get_port_info(self, port: int, protocol: str = "TCP") -> Dict[str, Any]:
        """
        Get information about a specific port.

        Args:
            port: Port number to look up
            protocol: Protocol (TCP or UDP)

        Returns:
            Dictionary with port information or None if not found
        """
        ports = self.scan()

        for p in ports:
            if p["port"] == port and p["protocol"].upper() == protocol.upper():
                return p

        return None

    def is_port_active(self, port: int, protocol: str = "TCP") -> bool:
        """
        Check if a specific port is currently active.

        Args:
            port: Port number to check
            protocol: Protocol (TCP or UDP)

        Returns:
            True if port is active, False otherwise
        """
        return self.get_port_info(port, protocol) is not None

    def get_network_interfaces(self) -> List[str]:
        """
        Get list of unique network interfaces (IP addresses) from active ports.

        Returns:
            List of unique IP addresses with ports bound to them
        """
        ports = self.scan()
        interfaces = set()

        for port in ports:
            ip = port.get("ip", "")
            if ip:
                interfaces.add(ip)

        # Sort interfaces: localhost first, then by IP
        def sort_key(ip):
            if ip in ("127.0.0.1", "::1", "localhost"):
                return (0, ip)
            elif ip.startswith("0.0.0.0") or ip == "::":
                return (1, ip)
            elif ip.startswith("192.168.") or ip.startswith("10.") or ip.startswith("172."):
                return (2, ip)
            else:
                return (3, ip)

        return sorted(interfaces, key=sort_key)

    @staticmethod
    def is_localhost(ip: str) -> bool:
        """Check if an IP address is a localhost address."""
        return ip in ("127.0.0.1", "::1", "localhost", "0.0.0.0", "::")

    @staticmethod
    def is_external(ip: str) -> bool:
        """Check if an IP address is an external/public interface."""
        if PortScanner.is_localhost(ip):
            return False
        # Wildcard addresses are both local and external
        if ip in ("0.0.0.0", "::"):
            return True
        # All other addresses are considered external
        return True

    @classmethod
    def cleanup_stale_timestamps(cls, active_ports: List[Dict[str, Any]]):
        """
        Clean up first-seen timestamps for ports that are no longer active.

        Args:
            active_ports: List of currently active ports from scan()
        """
        # Build set of active port keys
        active_keys = set()
        for port in active_ports:
            key = (port["port"], port["protocol"], port["pid"])
            active_keys.add(key)

        # Remove stale entries
        stale_keys = [k for k in cls._first_seen_times if k not in active_keys]
        for key in stale_keys:
            del cls._first_seen_times[key]

    @classmethod
    def reset_timestamps(cls):
        """Reset all first-seen timestamps. Useful for testing."""
        cls._first_seen_times.clear()

    @classmethod
    def get_time_filters(cls) -> List[Dict[str, Any]]:
        """
        Get available time filter options.

        Returns:
            List of filter option dictionaries with label and seconds
        """
        return [
            {"label": "All time", "seconds": None},
            {"label": "Last 5 minutes", "seconds": 5 * 60},
            {"label": "Last 15 minutes", "seconds": 15 * 60},
            {"label": "Last hour", "seconds": 60 * 60},
            {"label": "Last 24 hours", "seconds": 24 * 60 * 60},
        ]
