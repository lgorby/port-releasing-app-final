"""
Port Classifier Service - Classifies ports by risk level.
"""

from typing import Dict, Any, Optional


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

    def __init__(self):
        """Initialize the port classifier."""
        pass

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

        recommendations = {
            "safe": {
                "risk": "safe",
                "icon": "green",
                "description": description,
                "text": "Safe to close. This appears to be a user application or development server.",
            },
            "caution": {
                "risk": "caution",
                "icon": "yellow",
                "description": description,
                "text": "Proceed with caution. This may be a service that other applications depend on.",
            },
            "critical": {
                "risk": "critical",
                "icon": "red",
                "description": description,
                "text": "System-critical port. Closing this may affect system stability or connectivity.",
            },
        }

        return recommendations.get(risk, recommendations["caution"])
