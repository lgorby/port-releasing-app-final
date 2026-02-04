"""
Anomaly Detector Service - Detects unusual port activity patterns.
"""

from typing import Dict, Any, List, Optional, Set
from datetime import datetime, timedelta
from collections import defaultdict
import json
import os


class AnomalyDetector:
    """Service for detecting anomalous port activity patterns."""

    # Known system processes that commonly open ports (not anomalies)
    KNOWN_SYSTEM_PROCESSES = {
        "svchost.exe", "system", "services.exe", "lsass.exe",
        "csrss.exe", "wininit.exe", "smss.exe", "explorer.exe",
        "dashost.exe", "searchindexer.exe", "spoolsv.exe",
        "msdtc.exe", "wmiprvse.exe", "taskhost.exe",
        # Common applications
        "chrome.exe", "firefox.exe", "msedge.exe", "opera.exe",
        "spotify.exe", "discord.exe", "slack.exe", "teams.exe",
        "code.exe", "devenv.exe", "idea64.exe", "pycharm64.exe",
        "node.exe", "python.exe", "pythonw.exe", "java.exe", "javaw.exe",
        "docker.exe", "dockerd.exe", "containerd.exe",
        "postgres.exe", "mysqld.exe", "mongod.exe", "redis-server.exe",
        # Network services
        "nginx.exe", "httpd.exe", "inetinfo.exe", "w3wp.exe",
        # Security/AV
        "avp.exe", "mbam.exe", "nortonsecurity.exe",
        # Development tools
        "git.exe", "ssh.exe", "ssh-agent.exe",
        # macOS/Linux equivalents
        "launchd", "systemd", "init", "kworker", "kthreadd",
        "dockerd", "containerd-shim", "nginx", "apache2", "httpd",
        "postgres", "mysql", "mysqld", "redis-server", "mongod",
        "node", "python", "python3", "java", "ruby", "perl",
        "sshd", "ssh-agent", "gpg-agent",
    }

    # Threshold for spike detection (percentage increase)
    SPIKE_THRESHOLD = 50  # 50% increase is considered a spike

    # Minimum ports to consider for spike detection
    MIN_PORTS_FOR_SPIKE = 10

    def __init__(self, baseline_file: str = None):
        """Initialize the anomaly detector.

        Args:
            baseline_file: Optional path to persist baseline data
        """
        self.baseline_file = baseline_file or os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            ".port_baseline.json"
        )

        # Baseline data
        self.known_processes: Set[str] = set()  # Processes that have been seen before
        self.known_ports: Set[int] = set()  # Ports that have been seen before
        self.port_count_history: List[int] = []  # History of total port counts
        self.process_port_map: Dict[str, Set[int]] = defaultdict(set)  # Process -> ports seen

        # Current state
        self.last_scan_time: Optional[datetime] = None
        self.current_anomalies: List[Dict[str, Any]] = []

        # Load baseline if exists
        self._load_baseline()

    def _load_baseline(self):
        """Load baseline data from file if it exists."""
        try:
            if os.path.exists(self.baseline_file):
                with open(self.baseline_file, 'r') as f:
                    data = json.load(f)
                    self.known_processes = set(data.get("known_processes", []))
                    self.known_ports = set(data.get("known_ports", []))
                    self.port_count_history = data.get("port_count_history", [])
                    # Convert process_port_map values back to sets
                    for proc, ports in data.get("process_port_map", {}).items():
                        self.process_port_map[proc] = set(ports)
        except Exception:
            # If load fails, start fresh
            pass

    def _save_baseline(self):
        """Save baseline data to file."""
        try:
            data = {
                "known_processes": list(self.known_processes),
                "known_ports": list(self.known_ports),
                "port_count_history": self.port_count_history[-100:],  # Keep last 100
                "process_port_map": {k: list(v) for k, v in self.process_port_map.items()},
                "last_updated": datetime.now().isoformat(),
            }
            with open(self.baseline_file, 'w') as f:
                json.dump(data, f)
        except Exception:
            # Silently fail if can't save
            pass

    def analyze(self, ports: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze ports for anomalies and update baseline.

        Args:
            ports: List of port dictionaries from PortScanner

        Returns:
            List of anomaly dictionaries with details
        """
        self.current_anomalies = []

        # Extract current state
        current_processes = set()
        current_ports = set()
        current_process_ports = defaultdict(set)

        for port in ports:
            process = port.get("process", "Unknown").lower()
            port_num = port.get("port", 0)

            current_processes.add(process)
            current_ports.add(port_num)
            current_process_ports[process].add(port_num)

        # Detect anomalies
        self._detect_new_processes(current_processes, current_process_ports, ports)
        self._detect_port_spikes(len(ports))
        self._detect_new_ports_for_process(current_process_ports, ports)

        # Update baseline
        self._update_baseline(current_processes, current_ports, current_process_ports)

        self.last_scan_time = datetime.now()

        return self.current_anomalies

    def _detect_new_processes(
        self,
        current_processes: Set[str],
        current_process_ports: Dict[str, Set[int]],
        ports: List[Dict[str, Any]]
    ):
        """Detect new processes opening ports."""
        # Skip if no baseline yet (first run)
        if not self.known_processes:
            return

        new_processes = current_processes - self.known_processes - {p.lower() for p in self.KNOWN_SYSTEM_PROCESSES}

        # Filter out "unknown" process
        new_processes = {p for p in new_processes if p != "unknown"}

        for process in new_processes:
            # Find the port info for this process
            process_ports = current_process_ports.get(process, set())
            port_nums = list(process_ports)[:3]  # Limit to first 3 ports

            # Find PID from ports list
            pid = None
            for port in ports:
                if port.get("process", "").lower() == process:
                    pid = port.get("pid", 0)
                    break

            self.current_anomalies.append({
                "type": "new_process",
                "severity": "warning",
                "process": process,
                "pid": pid,
                "ports": port_nums,
                "message": f"New process '{process}' opened port{'s' if len(port_nums) > 1 else ''} {', '.join(map(str, port_nums))}",
                "suggestion": "Verify this is an expected application. If unfamiliar, investigate further.",
            })

    def _detect_port_spikes(self, current_count: int):
        """Detect sudden spikes in total port count."""
        if len(self.port_count_history) < 3:
            return

        # Calculate average of recent history
        recent_avg = sum(self.port_count_history[-10:]) / len(self.port_count_history[-10:])

        if recent_avg < self.MIN_PORTS_FOR_SPIKE:
            return

        # Check for significant increase
        increase_pct = ((current_count - recent_avg) / recent_avg) * 100

        if increase_pct >= self.SPIKE_THRESHOLD:
            self.current_anomalies.append({
                "type": "port_spike",
                "severity": "info",
                "current_count": current_count,
                "average_count": int(recent_avg),
                "increase_percent": int(increase_pct),
                "message": f"Unusual spike in open ports: {current_count} (normally ~{int(recent_avg)}, +{int(increase_pct)}%)",
                "suggestion": "Check for newly launched applications or potential unauthorized activity.",
            })

    def _detect_new_ports_for_process(
        self,
        current_process_ports: Dict[str, Set[int]],
        ports: List[Dict[str, Any]]
    ):
        """Detect known processes using new/unusual ports."""
        # Skip for now - this can generate too many false positives
        # Could be enabled with more sophisticated baseline learning
        pass

    def _update_baseline(
        self,
        current_processes: Set[str],
        current_ports: Set[int],
        current_process_ports: Dict[str, Set[int]]
    ):
        """Update baseline with current state."""
        self.known_processes.update(current_processes)
        self.known_ports.update(current_ports)
        self.port_count_history.append(len(current_ports))

        for process, ports in current_process_ports.items():
            self.process_port_map[process].update(ports)

        # Save periodically
        self._save_baseline()

    def get_anomalies(self) -> List[Dict[str, Any]]:
        """Get current anomalies."""
        return self.current_anomalies

    def has_anomalies(self) -> bool:
        """Check if there are any anomalies."""
        return len(self.current_anomalies) > 0

    def get_baseline_stats(self) -> Dict[str, Any]:
        """Get baseline statistics."""
        return {
            "known_processes": len(self.known_processes),
            "known_ports": len(self.known_ports),
            "history_length": len(self.port_count_history),
            "average_port_count": sum(self.port_count_history) / len(self.port_count_history) if self.port_count_history else 0,
        }

    def clear_baseline(self):
        """Clear all baseline data (start fresh)."""
        self.known_processes = set()
        self.known_ports = set()
        self.port_count_history = []
        self.process_port_map = defaultdict(set)
        self.current_anomalies = []

        # Remove baseline file
        try:
            if os.path.exists(self.baseline_file):
                os.remove(self.baseline_file)
        except Exception:
            pass
