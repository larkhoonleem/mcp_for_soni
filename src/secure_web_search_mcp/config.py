"""Configuration management for Secure Web Search MCP Server."""

from typing import Set
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # Domain filtering
    approved_domains: str = "wikipedia.org,github.com,stackoverflow.com,python.org"

    # Rate limiting (requests per minute)
    rate_limit_standard: int = 100
    rate_limit_exec: int = 1000
    rate_limit_contractor: int = 50

    # Audit logging
    audit_log_path: str = "./logs/audit.log"
    enable_audit_logging: bool = True

    # Search API configuration
    search_api_key: str = ""
    search_api_url: str = ""

    # Policy version
    policy_version: str = "v1.0.0"

    @property
    def approved_domains_set(self) -> Set[str]:
        """Get approved domains as a set."""
        return {domain.strip().lower() for domain in self.approved_domains.split(",")}

    def get_rate_limit(self, client_id: str) -> int:
        """Get rate limit based on client ID prefix."""
        if client_id.startswith("exec_"):
            return self.rate_limit_exec
        elif client_id.startswith("contractor_"):
            return self.rate_limit_contractor
        else:
            return self.rate_limit_standard


# Global settings instance
settings = Settings()
