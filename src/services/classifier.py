"""
Port Classifier Service - Classifies ports by risk level.
"""

from typing import Dict, Any, Optional, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .vulnerability_db import VulnerabilityDatabase


class PortClassifier:
    """Service for classifying ports by risk level."""

    # Well-known port descriptions
    PORT_DESCRIPTIONS = {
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

    # Development server ports (typically safe to close)
    DEV_PORTS = {
        3000,  # React/Node default
        3001,
        3002,
        4000,
        4200,  # Angular
        5000,  # Flask
        5001,
        5173,  # Vite
        8000,  # Django/FastAPI
        8080,  # Various
        8081,
        8888,  # Jupyter
        9000,
    }

    # Database and service ports (caution)
    SERVICE_PORTS = {
        3306,   # MySQL
        5432,   # PostgreSQL
        27017,  # MongoDB
        6379,   # Redis
        5672,   # RabbitMQ
        9200,   # Elasticsearch
        11211,  # Memcached
    }

    # System critical ports (don't touch)
    CRITICAL_PORTS = {
        22,   # SSH
        53,   # DNS
        80,   # HTTP (might be critical on servers)
        443,  # HTTPS
        445,  # SMB
        548,  # AFP
        631,  # CUPS
    }

    # Suspicious/malware ports - commonly used by malware, backdoors, or exploits
    SUSPICIOUS_PORTS = {
        4444: "Metasploit default listener (commonly used by malware)",
        5555: "Android Debug Bridge (potential backdoor access)",
        6666: "Mstream backdoor / DDoS tool",
        6667: "IRC (commonly used for botnet C&C)",
        6668: "IRC alternative (botnet C&C)",
        6669: "IRC alternative (botnet C&C)",
        12345: "NetBus trojan",
        12346: "NetBus trojan",
        20034: "NetBus Pro trojan",
        31337: "Back Orifice trojan (Elite)",
        31338: "Back Orifice / DeepBO trojan",
        27374: "SubSeven trojan",
        1243: "SubSeven trojan",
        1234: "Common malware port",
        9999: "Crypto miner / backdoor",
        8888: "Common malware port (also Jupyter)",
        666: "Doom game / Satan backdoor",
        1337: "Elite / common exploit port",
        4321: "Reverse shell common port",
        5900: "VNC (potential unauthorized remote access)",
        5901: "VNC",
        5902: "VNC",
        3127: "MyDoom worm",
        3128: "MyDoom worm / Squid proxy",
        32764: "Router backdoor (Netgear, Linksys, etc.)",
        65535: "Suspicious high port (common backdoor)",
        1433: "SQL Server (common attack target)",
        1434: "SQL Server browser (common attack target)",
        3306: "MySQL (common attack target)",
        9001: "Tor directory / common C&C port",
        9050: "Tor SOCKS proxy",
        9051: "Tor control port",
    }

    def __init__(self, vulnerability_db: "VulnerabilityDatabase" = None):
        """Initialize the port classifier.

        Args:
            vulnerability_db: Optional VulnerabilityDatabase instance for vulnerability checks
        """
        self.vulnerability_db = vulnerability_db

    def classify(self, port_info: Dict[str, Any]) -> str:
        """
        Classify a port by risk level.

        Args:
            port_info: Dictionary containing port information

        Returns:
            Risk level: "safe", "caution", or "critical"
        """
        port = port_info.get("port", 0)
        process = port_info.get("process", "").lower()
        pid = port_info.get("pid", 0)

        # System processes are always critical
        if self._is_system_process(process, pid):
            return "critical"

        # Check critical ports first
        if port in self.CRITICAL_PORTS:
            return "critical"

        # Well-known system ports (below 1024)
        if port < 1024:
            return "critical"

        # Service/database ports need caution
        if port in self.SERVICE_PORTS:
            return "caution"

        # Development ports are generally safe
        if port in self.DEV_PORTS:
            return "safe"

        # High ports owned by user processes are safe
        if port >= 1024 and not self._is_system_process(process, pid):
            return "safe"

        # Default to caution for unknown cases
        return "caution"

    def _is_system_process(self, process: str, pid: int) -> bool:
        """Check if a process is a system process."""
        system_processes = {
            "system",
            "systemd",
            "init",
            "kernel",
            "launchd",
            "services.exe",
            "svchost.exe",
            "csrss.exe",
            "lsass.exe",
            "winlogon.exe",
        }

        # PID 0-4 are typically system
        if pid <= 4:
            return True

        return process.lower() in system_processes

    def get_description(self, port: int) -> Optional[str]:
        """
        Get description for a well-known port.

        Args:
            port: Port number

        Returns:
            Description string or None if unknown
        """
        return self.PORT_DESCRIPTIONS.get(port)

    def is_suspicious(self, port_info: Dict[str, Any]) -> bool:
        """
        Check if a port is suspicious/potentially malicious.

        Args:
            port_info: Dictionary containing port information

        Returns:
            True if the port is suspicious, False otherwise
        """
        port = port_info.get("port", 0)
        return port in self.SUSPICIOUS_PORTS

    def get_suspicious_reason(self, port: int) -> Optional[str]:
        """
        Get the reason why a port is considered suspicious.

        Args:
            port: Port number

        Returns:
            Reason string or None if not suspicious
        """
        return self.SUSPICIOUS_PORTS.get(port)

    def get_recommendation(self, port_info: Dict[str, Any]) -> Dict[str, str]:
        """
        Get a recommendation for a port.

        Args:
            port_info: Dictionary containing port information

        Returns:
            Dictionary with risk level, description, and recommendation text
        """
        port = port_info.get("port", 0)
        risk = self.classify(port_info)
        description = self.get_description(port) or "Unknown service"
        is_suspicious = self.is_suspicious(port_info)
        suspicious_reason = self.get_suspicious_reason(port)

        recommendations = {
            "safe": {
                "risk": "safe",
                "icon": "green",
                "description": description,
                "text": "Safe to close. This appears to be a user application or development server.",
                "suspicious": False,
                "suspicious_reason": None,
            },
            "caution": {
                "risk": "caution",
                "icon": "yellow",
                "description": description,
                "text": "Proceed with caution. This may be a service that other applications depend on.",
                "suspicious": False,
                "suspicious_reason": None,
            },
            "critical": {
                "risk": "critical",
                "icon": "red",
                "description": description,
                "text": "System-critical port. Closing this may affect system stability or connectivity.",
                "suspicious": False,
                "suspicious_reason": None,
            },
        }

        result = recommendations.get(risk, recommendations["caution"])

        # Override if suspicious
        if is_suspicious:
            result["suspicious"] = True
            result["suspicious_reason"] = suspicious_reason
            result["icon"] = "purple"  # Special color for suspicious ports
            result["text"] = f"⚠️ SUSPICIOUS PORT: {suspicious_reason}. Consider investigating this activity."

        return result

    def has_conflict(self, port_info: Dict[str, Any]) -> bool:
        """
        Check if a port has a conflict (multiple processes).

        Args:
            port_info: Dictionary containing port information

        Returns:
            True if port has conflict, False otherwise
        """
        return port_info.get("has_conflict", False)

    def has_socket_issue(self, port_info: Dict[str, Any]) -> bool:
        """
        Check if a port has socket state issues (TIME_WAIT, etc).

        Args:
            port_info: Dictionary containing port information

        Returns:
            True if port has socket state issues, False otherwise
        """
        return port_info.get("has_time_wait", False)

    def get_conflict_info(self, port_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Get detailed conflict information for a port.

        Args:
            port_info: Dictionary containing port information

        Returns:
            Dictionary with conflict details or None if no conflict
        """
        has_conflict = port_info.get("has_conflict", False)
        has_time_wait = port_info.get("has_time_wait", False)

        if not has_conflict and not has_time_wait:
            return None

        conflict_info = {
            "type": [],
            "message": "",
            "suggestion": "",
        }

        port = port_info.get("port", 0)
        protocol = port_info.get("protocol", "TCP")

        if has_conflict:
            processes = port_info.get("conflict_processes", [])
            pids = port_info.get("conflict_pids", [])
            conflict_info["type"].append("process_conflict")
            conflict_info["message"] = f"Multiple processes bound to {protocol} port {port}: {', '.join(processes)}"
            conflict_info["conflicting_processes"] = processes
            conflict_info["conflicting_pids"] = pids
            conflict_info["suggestion"] = "Release one of the conflicting processes to free the port."

        if has_time_wait:
            states = port_info.get("socket_states", [])
            conflict_info["type"].append("socket_state")
            if has_conflict:
                conflict_info["message"] += f"\nSocket in problematic state: {', '.join(states)}"
            else:
                conflict_info["message"] = f"Port {port} has connections in problematic state: {', '.join(states)}"
            conflict_info["socket_states"] = states
            if not conflict_info["suggestion"]:
                conflict_info["suggestion"] = "Wait for connection to fully close or restart the application."

        return conflict_info

    def has_vulnerabilities(self, port_info: Dict[str, Any]) -> bool:
        """Check if a port's service has known vulnerabilities.

        Args:
            port_info: Dictionary containing port information

        Returns:
            True if vulnerabilities are found, False otherwise
        """
        if not self.vulnerability_db:
            return False

        vulnerabilities = self.vulnerability_db.check_vulnerabilities(port_info)
        return len(vulnerabilities) > 0

    def get_vulnerability_info(self, port_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Get detailed vulnerability information for a port.

        Args:
            port_info: Dictionary containing port information

        Returns:
            Dictionary with vulnerability summary, or None if no vulnerabilities
        """
        if not self.vulnerability_db:
            return None

        return self.vulnerability_db.get_vulnerability_summary(port_info)

    def get_service_name(self, port_info: Dict[str, Any]) -> Optional[str]:
        """Get the detected service name for a port.

        Args:
            port_info: Dictionary containing port information

        Returns:
            Service name or None if unknown
        """
        if not self.vulnerability_db:
            return None

        return self.vulnerability_db.get_service_name(port_info)
