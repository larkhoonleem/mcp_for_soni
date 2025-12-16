"""Audit logging functionality."""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any


class AuditLogger:
    """Audit logger for compliance and security monitoring."""

    def __init__(self, log_path: str, enabled: bool = True):
        """
        Initialize audit logger.

        Args:
            log_path: Path to audit log file
            enabled: Whether logging is enabled
        """
        self.enabled = enabled
        self.log_path = Path(log_path)

        if self.enabled:
            # Create log directory if it doesn't exist
            self.log_path.parent.mkdir(parents=True, exist_ok=True)

            # Configure logger
            self.logger = logging.getLogger("audit")
            self.logger.setLevel(logging.INFO)

            # File handler with JSON formatting
            handler = logging.FileHandler(self.log_path, encoding="utf-8")
            handler.setLevel(logging.INFO)

            # Use simple format - we'll structure as JSON in the message
            formatter = logging.Formatter("%(message)s")
            handler.setFormatter(formatter)

            self.logger.addHandler(handler)

    def log_search(
        self,
        client_id: str,
        query: str,
        status: str,
        results_count: int = 0,
        error_message: Optional[str] = None,
        policy_version: str = "v1.0.0",
        additional_data: Optional[Dict[str, Any]] = None
    ):
        """
        Log a search request for audit trail.

        Args:
            client_id: Client identifier
            query: Search query
            status: Request status (success, denied, error)
            results_count: Number of results returned
            error_message: Error message if status is error
            policy_version: Security policy version
            additional_data: Additional audit data
        """
        if not self.enabled:
            return

        audit_record = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "event_type": "web_search",
            "client_id": client_id,
            "query": query,
            "status": status,
            "results_count": results_count,
            "policy_version": policy_version,
        }

        if error_message:
            audit_record["error_message"] = error_message

        if additional_data:
            audit_record.update(additional_data)

        # Log as JSON
        self.logger.info(json.dumps(audit_record))

    def log_rate_limit(
        self,
        client_id: str,
        query: str,
        limit: int,
        policy_version: str = "v1.0.0"
    ):
        """Log rate limit violation."""
        self.log_search(
            client_id=client_id,
            query=query,
            status="rate_limited",
            error_message=f"Rate limit exceeded: {limit} requests/minute",
            policy_version=policy_version,
            additional_data={"rate_limit": limit}
        )

    def log_domain_violation(
        self,
        client_id: str,
        query: str,
        blocked_domain: str,
        policy_version: str = "v1.0.0"
    ):
        """Log domain filtering violation."""
        self.log_search(
            client_id=client_id,
            query=query,
            status="domain_blocked",
            error_message=f"Domain not approved: {blocked_domain}",
            policy_version=policy_version,
            additional_data={"blocked_domain": blocked_domain}
        )

    def log_error(
        self,
        client_id: str,
        query: str,
        error: str,
        policy_version: str = "v1.0.0"
    ):
        """Log system error."""
        self.log_search(
            client_id=client_id,
            query=query,
            status="error",
            error_message=error,
            policy_version=policy_version
        )
