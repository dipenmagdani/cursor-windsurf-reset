"""Configuration management for the reset tool."""

import json
import os
from pathlib import Path
from typing import Dict, List, Any, Optional

class Config:
    """Configuration manager for the application."""
    
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.version = data.get('version', '1.0.0')
        self.applications = data.get('applications', {})
        self.cleaning_options = data.get('cleaning_options', {})
        self.backup_options = data.get('backup_options', {})
        self.safety_options = data.get('safety_options', {})
    
    @classmethod
    def load(cls, config_path: Optional[str] = None) -> 'Config':
        """Load configuration from file or return default."""
        if config_path and Path(config_path).exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls(data)
        
        # Try default locations
        default_paths = [
            'reset_config.json',
            Path(__file__).parent.parent / 'reset_config.json'
        ]
        
        for path in default_paths:
            if Path(path).exists():
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return cls(data)
        
        # Return default config
        return cls(cls.get_default_config())
    
    @staticmethod
    def get_default_config() -> Dict[str, Any]:
        """Get default configuration."""
        return {
            "version": "1.0.0",
            "description": "Cursor & Windsurf Reset Config",
            "applications": {
                "cursor": {
                    "display_name": "Cursor",
                    "process_names": ["cursor", "cursor.exe"],
                    "data_paths": {
                        "windows": [
                            "%APPDATA%/Cursor",
                            "%LOCALAPPDATA%/Cursor",
                            "%APPDATA%/cursor-ai",
                            "%LOCALAPPDATA%/cursor-ai"
                        ],
                        "darwin": [
                            "~/Library/Application Support/Cursor",
                            "~/Library/Application Support/cursor-ai"
                        ],
                        "linux": [
                            "~/.config/Cursor",
                            "~/.config/cursor-ai"
                        ]
                    }
                },
                "windsurf": {
                    "display_name": "Windsurf",
                    "process_names": ["windsurf", "windsurf.exe", "Windsurf"],
                    "data_paths": {
                        "windows": [
                            "%APPDATA%/Windsurf",
                            "%LOCALAPPDATA%/Windsurf",
                            "%APPDATA%/windsurf-ai",
                            "%LOCALAPPDATA%/windsurf-ai",
                            "%APPDATA%/Codeium/Windsurf",
                            "%LOCALAPPDATA%/Codeium/Windsurf"
                        ],
                        "darwin": [
                            "~/Library/Application Support/Windsurf",
                            "~/Library/Application Support/windsurf-ai",
                            "~/Library/Application Support/Codeium/Windsurf"
                        ],
                        "linux": [
                            "~/.config/Windsurf",
                            "~/.config/windsurf-ai",
                            "~/.config/Codeium/Windsurf"
                        ]
                    }
                }
            },
            "cleaning_options": {
                "telemetry_keys": [
                    "machineId",
                    "telemetry.machineId",
                    "telemetryMachineId",
                    "deviceId",
                    "telemetry.deviceId",
                    "lastSessionId",
                    "sessionId",
                    "installationId",
                    "sqmUserId",
                    "sqmMachineId",
                    "clientId",
                    "instanceId"
                ],
                "session_keys": [
                    "lastSessionDate",
                    "sessionStartTime",
                    "userSession",
                    "authToken",
                    "accessToken",
                    "refreshToken",
                    "bearerToken",
                    "apiKey",
                    "userToken"
                ],
                "database_keywords": [
                    "augment",
                    "account",
                    "session",
                    "user",
                    "login",
                    "auth",
                    "token",
                    "credential",
                    "profile",
                    "identity"
                ],
                "cache_directories": [
                    "IndexedDB",
                    "Local Storage",
                    "Cache",
                    "Code Cache",
                    "GPUCache",
                    "blob_storage",
                    "logs",
                    "User/workspaceStorage",
                    "User/History",
                    "User/logs",
                    "CachedData",
                    "CachedExtensions",
                    "ShaderCache",
                    "WebStorage"
                ],
                "database_files": [
                    "state.vscdb",
                    "storage.json",
                    "preferences.json",
                    "settings.json"
                ],
                "cache_table_patterns": [
                    "cache",
                    "session",
                    "temp",
                    "log",
                    "history",
                    "recent",
                    "workspace",
                    "project"
                ]
            },
            "backup_options": {
                "enabled": True,
                "compression": False,
                "retention_days": 30,
                "max_backup_size_mb": 1000
            },
            "safety_options": {
                "require_confirmation": True,
                "check_running_processes": True,
                "create_restore_script": True,
                "verify_backups": True
            }
        }
    
    def save(self, config_path: str):
        """Save configuration to file."""
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
    
    def get_app_config(self, app_name: str) -> Dict[str, Any]:
        """Get configuration for a specific application."""
        return self.applications.get(app_name, {})
    
    def get_data_paths(self, app_name: str, platform: str) -> List[str]:
        """Get data paths for an application on a specific platform."""
        app_config = self.get_app_config(app_name)
        return app_config.get('data_paths', {}).get(platform, [])
    
    def get_process_names(self, app_name: str) -> List[str]:
        """Get process names for an application."""
        app_config = self.get_app_config(app_name)
        return app_config.get('process_names', [app_name])
    
    def get_display_name(self, app_name: str) -> str:
        """Get display name for an application."""
        app_config = self.get_app_config(app_name)
        return app_config.get('display_name', app_name.title())