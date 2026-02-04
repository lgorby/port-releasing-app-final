"""
Port Scanner Service - Scans system for active network ports.
"""

import psutil
from typing import List, Dict, Any, Tuple


class PortScanError(Exception):
    """Exception raised when port scanning fails."""

    def __init__(self, message: str, original_error: Exception = None):
        self.message = message
        self.original_error = original_error
        super().__init__(self.message)


class PortScanner:
    """Service for scanning active network ports on the system."""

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

                port_info = {
                    "port": conn.laddr.port,
                    "protocol": self._get_protocol(conn.type),
                    "process": self._get_process_name(conn.pid),
                    "pid": conn.pid or 0,
                    "status": conn.status if hasattr(conn, 'status') else "UNKNOWN",
                    "local_address": f"{conn.laddr.ip}:{conn.laddr.port}",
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

        # Remove duplicates based on port and protocol
        seen = set()
        unique_ports = []
        for port in ports:
            key = (port["port"], port["protocol"])
            if key not in seen:
                seen.add(key)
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
