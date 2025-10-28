"""Application discovery functionality."""

import logging
from pathlib import Path
from typing import Dict, Any

try:
    from .config import Config
    from .utils import get_platform, expand_path, get_directory_size, is_process_running
except ImportError:
    from config import Config
    from utils import get_platform, expand_path, get_directory_size, is_process_running

logger = logging.getLogger(__name__)

class AppDiscovery:
    """Handles discovery of installed applications."""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform = get_platform()
    
    def discover_apps(self) -> Dict[str, Dict[str, Any]]:
        """Discover all configured applications."""
        apps = {}
        
        for app_name in self.config.applications:
            apps[app_name] = self.discover_app(app_name)
        
        return apps
    
    def discover_app(self, app_name: str) -> Dict[str, Any]:
        """Discover a specific application."""
        app_config = self.config.get_app_config(app_name)
        
        if not app_config:
            return {
                'display_name': app_name.title(),
                'found': False,
                'path': '',
                'size': 0,
                'running': False
            }
        
        display_name = self.config.get_display_name(app_name)
        data_paths = self.config.get_data_paths(app_name, self.platform)
        process_names = self.config.get_process_names(app_name)
        
        # Find the application data directory
        app_path = self._find_app_path(data_paths)
        
        found = app_path is not None
        
        # Calculate directory size if found
        size = 0
        if found:
            size = get_directory_size(app_path)
        
        # Check if application is running
        running = is_process_running(process_names)
        
        logger.debug(f"Discovered {app_name}: found={found}, path={app_path}, size={size}, running={running}")
        
        return {
            'display_name': display_name,
            'found': found,
            'path': str(app_path) if app_path else '',
            'size': size,
            'running': running
        }
    
    def _find_app_path(self, data_paths: list) -> Path:
        """Find the first existing data path for an application."""
        for path_template in data_paths:
            try:
                expanded_path = expand_path(path_template)
                if expanded_path.exists() and expanded_path.is_dir():
                    logger.debug(f"Found app path: {expanded_path}")
                    return expanded_path
            except Exception as e:
                logger.debug(f"Error checking path {path_template}: {e}")
                continue
        
        return None