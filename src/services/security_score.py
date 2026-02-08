"""
Security Score Service - Calculates overall system security score.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class ScoreBreakdown:
    """Breakdown of security score components."""
    total_score: int  # 0-100
    base_score: int  # Starting score

    # Deductions
    suspicious_ports_deduction: int
    critical_ports_deduction: int
    caution_ports_deduction: int
    anomaly_deduction: int
    conflict_deduction: int
    high_port_count_deduction: int

    # Details for tooltip
    suspicious_count: int
    critical_count: int
    caution_count: int
    anomaly_count: int
    conflict_count: int
    total_ports: int

    # Grade representation
    grade: str  # A, B, C, D, F
    status: str  # "good", "caution", "poor"
    color: str  # Color code for UI


class SecurityScore:
    """Service for calculating system security score."""

    # Base score (perfect security)
    BASE_SCORE = 100

    # Deduction weights
    SUSPICIOUS_PORT_PENALTY = 15  # Per suspicious port
    CRITICAL_PORT_PENALTY = 3    # Per critical port (system ports exist, minor penalty)
    CAUTION_PORT_PENALTY = 1     # Per caution port (expected on most systems)
    ANOMALY_PENALTY = 8          # Per anomaly detected
    CONFLICT_PENALTY = 5         # Per port conflict

    # Port count thresholds
    HIGH_PORT_THRESHOLD = 100    # More than this starts to deduct
    PORT_COUNT_PENALTY = 0.1     # Per port over threshold
    MAX_PORT_PENALTY = 15        # Maximum penalty for high port count

    # Grade thresholds
    GRADE_THRESHOLDS = {
        90: ("A", "good", "#4CAF50"),      # 90-100: Excellent
        80: ("B", "good", "#8BC34A"),      # 80-89: Good
        70: ("C", "caution", "#FFC107"),   # 70-79: Fair
        60: ("D", "caution", "#FF9800"),   # 60-69: Poor
        0: ("F", "poor", "#F44336"),       # 0-59: Critical
    }

    def __init__(self, classifier=None):
        """Initialize security score service.

        Args:
            classifier: Optional PortClassifier instance for port analysis
        """
        self.classifier = classifier
        self._last_breakdown: Optional[ScoreBreakdown] = None

    def calculate(
        self,
        ports: List[Dict[str, Any]],
        anomalies: List[Dict[str, Any]] = None,
        classifier=None
    ) -> ScoreBreakdown:
        """Calculate security score based on current port state.

        Args:
            ports: List of port dictionaries from PortScanner
            anomalies: List of anomaly dictionaries from AnomalyDetector
            classifier: Optional PortClassifier for risk classification

        Returns:
            ScoreBreakdown with detailed score information
        """
        if anomalies is None:
            anomalies = []

        # Use provided classifier or instance classifier
        clf = classifier or self.classifier

        # Count ports by category
        suspicious_count = 0
        critical_count = 0
        caution_count = 0
        conflict_count = 0

        for port in ports:
            # Count suspicious ports
            if clf and clf.is_suspicious(port):
                suspicious_count += 1

            # Classify by risk level
            if clf:
                risk = clf.classify(port)
                if risk == "critical":
                    critical_count += 1
                elif risk == "caution":
                    caution_count += 1

            # Count conflicts
            if port.get("has_conflict", False) or port.get("has_time_wait", False):
                conflict_count += 1

        # Calculate deductions
        suspicious_deduction = min(suspicious_count * self.SUSPICIOUS_PORT_PENALTY, 60)
        critical_deduction = min(critical_count * self.CRITICAL_PORT_PENALTY, 20)
        caution_deduction = min(caution_count * self.CAUTION_PORT_PENALTY, 10)
        anomaly_deduction = min(len(anomalies) * self.ANOMALY_PENALTY, 25)
        conflict_deduction = min(conflict_count * self.CONFLICT_PENALTY, 15)

        # High port count penalty
        total_ports = len(ports)
        excess_ports = max(0, total_ports - self.HIGH_PORT_THRESHOLD)
        port_count_deduction = min(
            int(excess_ports * self.PORT_COUNT_PENALTY),
            self.MAX_PORT_PENALTY
        )

        # Calculate total score
        total_deduction = (
            suspicious_deduction +
            critical_deduction +
            caution_deduction +
            anomaly_deduction +
            conflict_deduction +
            port_count_deduction
        )

        total_score = max(0, self.BASE_SCORE - total_deduction)

        # Determine grade
        grade, status, color = self._get_grade(total_score)

        breakdown = ScoreBreakdown(
            total_score=total_score,
            base_score=self.BASE_SCORE,
            suspicious_ports_deduction=suspicious_deduction,
            critical_ports_deduction=critical_deduction,
            caution_ports_deduction=caution_deduction,
            anomaly_deduction=anomaly_deduction,
            conflict_deduction=conflict_deduction,
            high_port_count_deduction=port_count_deduction,
            suspicious_count=suspicious_count,
            critical_count=critical_count,
            caution_count=caution_count,
            anomaly_count=len(anomalies),
            conflict_count=conflict_count,
            total_ports=total_ports,
            grade=grade,
            status=status,
            color=color,
        )

        self._last_breakdown = breakdown
        return breakdown

    def _get_grade(self, score: int) -> tuple:
        """Get grade, status, and color for a given score.

        Args:
            score: Security score (0-100)

        Returns:
            Tuple of (grade, status, color)
        """
        for threshold, (grade, status, color) in sorted(
            self.GRADE_THRESHOLDS.items(), reverse=True
        ):
            if score >= threshold:
                return grade, status, color
        return "F", "poor", "#F44336"

    def get_last_breakdown(self) -> Optional[ScoreBreakdown]:
        """Get the last calculated breakdown."""
        return self._last_breakdown

    def get_explanation(self, breakdown: ScoreBreakdown = None) -> str:
        """Get human-readable explanation of the score.

        Args:
            breakdown: Optional ScoreBreakdown, uses last if not provided

        Returns:
            Multi-line explanation string
        """
        bd = breakdown or self._last_breakdown
        if not bd:
            return "No score calculated yet."

        lines = [
            f"Security Score: {bd.total_score}/100 (Grade: {bd.grade})",
            "",
            "Score Breakdown:",
            f"  Base Score: {bd.base_score}",
        ]

        if bd.suspicious_ports_deduction > 0:
            lines.append(f"  - Suspicious Ports ({bd.suspicious_count}): -{bd.suspicious_ports_deduction}")

        if bd.critical_ports_deduction > 0:
            lines.append(f"  - Critical Ports ({bd.critical_count}): -{bd.critical_ports_deduction}")

        if bd.caution_ports_deduction > 0:
            lines.append(f"  - Caution Ports ({bd.caution_count}): -{bd.caution_ports_deduction}")

        if bd.anomaly_deduction > 0:
            lines.append(f"  - Anomalies ({bd.anomaly_count}): -{bd.anomaly_deduction}")

        if bd.conflict_deduction > 0:
            lines.append(f"  - Port Conflicts ({bd.conflict_count}): -{bd.conflict_deduction}")

        if bd.high_port_count_deduction > 0:
            lines.append(f"  - High Port Count ({bd.total_ports}): -{bd.high_port_count_deduction}")

        lines.append("")
        lines.append(f"Total Ports Monitored: {bd.total_ports}")

        return "\n".join(lines)

    def get_tooltip_text(self, breakdown: ScoreBreakdown = None) -> str:
        """Get formatted tooltip text for the score widget.

        Args:
            breakdown: Optional ScoreBreakdown, uses last if not provided

        Returns:
            Formatted tooltip string
        """
        bd = breakdown or self._last_breakdown
        if not bd:
            return "Security score not yet calculated"

        lines = [
            f"Security Score: {bd.total_score}/100",
            f"Grade: {bd.grade}",
            "",
            "Contributing Factors:",
        ]

        factors = []
        if bd.suspicious_count > 0:
            factors.append(f"  {bd.suspicious_count} suspicious port(s)")
        if bd.critical_count > 0:
            factors.append(f"  {bd.critical_count} critical port(s)")
        if bd.caution_count > 0:
            factors.append(f"  {bd.caution_count} caution port(s)")
        if bd.anomaly_count > 0:
            factors.append(f"  {bd.anomaly_count} anomaly(ies)")
        if bd.conflict_count > 0:
            factors.append(f"  {bd.conflict_count} port conflict(s)")
        if bd.high_port_count_deduction > 0:
            factors.append(f"  {bd.total_ports} ports (high count)")

        if not factors:
            factors.append("  No issues detected!")

        lines.extend(factors)

        return "\n".join(lines)

    def estimate_improvement(self, alert_type: str) -> int:
        """Estimate score improvement if one item of the given type is resolved.

        Args:
            alert_type: One of "suspicious", "critical", "caution", "anomaly", "conflict"

        Returns:
            Estimated points improvement (0 if no improvement possible)
        """
        bd = self._last_breakdown
        if not bd:
            return 0

        type_map = {
            "suspicious": (self.SUSPICIOUS_PORT_PENALTY, bd.suspicious_ports_deduction,
                           bd.suspicious_count, 60),
            "critical": (self.CRITICAL_PORT_PENALTY, bd.critical_ports_deduction,
                         bd.critical_count, 20),
            "caution": (self.CAUTION_PORT_PENALTY, bd.caution_ports_deduction,
                        bd.caution_count, 10),
            "anomaly": (self.ANOMALY_PENALTY, bd.anomaly_deduction,
                        bd.anomaly_count, 25),
            "conflict": (self.CONFLICT_PENALTY, bd.conflict_deduction,
                         bd.conflict_count, 15),
        }

        if alert_type not in type_map:
            return 0

        penalty_per_item, current_deduction, current_count, cap = type_map[alert_type]

        if current_count <= 0 or current_deduction <= 0:
            return 0

        new_count = max(0, current_count - 1)
        new_deduction = min(new_count * penalty_per_item, cap)
        improvement = current_deduction - new_deduction

        max_possible = 100 - bd.total_score
        return min(improvement, max_possible)

    @staticmethod
    def get_grade_descriptions() -> Dict[str, str]:
        """Get descriptions for each grade level."""
        return {
            "A": "Excellent - Your system has minimal security concerns.",
            "B": "Good - Your system is reasonably secure with minor issues.",
            "C": "Fair - Some security concerns should be addressed.",
            "D": "Poor - Multiple security issues need attention.",
            "F": "Critical - Immediate action recommended.",
        }
