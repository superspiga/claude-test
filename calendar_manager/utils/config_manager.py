"""Configuration manager for multi-account calendar"""

import os
import yaml
from typing import Dict, List, Any
from pathlib import Path


class ConfigManager:
    """Manages configuration for multiple calendar accounts"""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration manager

        Args:
            config_path: Path to configuration file
        """
        self.config_path = Path(config_path)
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_path}\n"
                f"Copy config.yaml.example to config.yaml and configure your accounts."
            )

        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)

        return config

    def get_accounts(self) -> List[Dict[str, Any]]:
        """Get all configured accounts"""
        return self.config.get('accounts', [])

    def get_enabled_accounts(self) -> List[Dict[str, Any]]:
        """Get only enabled accounts"""
        return [acc for acc in self.get_accounts() if acc.get('enabled', False)]

    def get_account_by_name(self, name: str) -> Dict[str, Any]:
        """Get account configuration by name"""
        for account in self.get_accounts():
            if account.get('name') == name:
                return account
        raise ValueError(f"Account '{name}' not found in configuration")

    def get_settings(self) -> Dict[str, Any]:
        """Get general settings"""
        return self.config.get('settings', {})

    def get_timezone(self) -> str:
        """Get configured timezone"""
        return self.get_settings().get('timezone', 'UTC')

    def get_days_range(self) -> int:
        """Get configured days range for fetching events"""
        return self.get_settings().get('days_range', 30)

    def get_date_format(self) -> str:
        """Get configured date format"""
        return self.get_settings().get('date_format', '%Y-%m-%d %H:%M')

    def get_password(self, password_env: str) -> str:
        """
        Get password from environment variable

        Args:
            password_env: Name of environment variable

        Returns:
            Password value

        Raises:
            ValueError: If environment variable is not set
        """
        password = os.environ.get(password_env)
        if not password:
            raise ValueError(
                f"Environment variable '{password_env}' is not set. "
                f"Please set it with your password."
            )
        return password
