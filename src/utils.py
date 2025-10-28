"""Utility functions for the reset tool."""

import os
import sys
import logging
import platform
from pathlib import Path
from typing import Union

def setup_logging(verbose: bool = False):
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    
    # Configure logging
    logging.basicConfig(
        level=level,
        format='%(levelname)s: %(message)s',
        handlers=[logging.StreamHandler(sys.stdout)]
    )

def get_platform() -> str:
    """Get the current platform name."""
    system = platform.system().lower()
    if system == 'darwin':
        return 'darwin'
    elif system == 'windows':
        return 'windows'
    else:
        return 'linux'

def expand_path(path_template: str) -> Path:
    """Expand path template with environment variables."""
    # Handle ~ for home directory
    if path_template.startswith('~'):
        path_template = str(Path.home()) + path_template[1:]
    
    # Handle Windows environment variables (%VAR%)
    if '%' in path_template:
        import re
        def replace_env_var(match):
            var_name = match.group(1)
            return os.environ.get(var_name, match.group(0))
        
        path_template = re.sub(r'%([^%]+)%', replace_env_var, path_template)
    
    # Handle Unix environment variables ($VAR)
    path_template = os.path.expandvars(path_template)
    
    # Convert to Path object and resolve
    return Path(path_template).expanduser().resolve()

def format_size(size_bytes: int) -> str:
    """Format file size in human readable format."""
    if size_bytes == 0:
        return "0 B"
    
    units = ['B', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    size = float(size_bytes)
    
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    
    if unit_index == 0:
        return f"{int(size)} {units[unit_index]}"
    else:
        return f"{size:.1f} {units[unit_index]}"

def get_directory_size(directory: Union[str, Path]) -> int:
    """Calculate the total size of a directory."""
    directory = Path(directory)
    total_size = 0
    
    try:
        for file_path in directory.rglob('*'):
            if file_path.is_file():
                try:
                    total_size += file_path.stat().st_size
                except (OSError, IOError):
                    # Skip files that can't be accessed
                    continue
    except (OSError, IOError):
        # Skip directories that can't be accessed
        pass
    
    return total_size

def is_process_running(process_names: list) -> bool:
    """Check if any of the given processes are running."""
    try:
        import psutil
        
        # Get all running process names
        running_processes = set()
        for proc in psutil.process_iter(['name']):
            try:
                running_processes.add(proc.info['name'].lower())
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        # Check if any of our target processes are running
        for process_name in process_names:
            if process_name.lower() in running_processes:
                return True
        
        return False
    
    except ImportError:
        # Fallback method without psutil
        return _is_process_running_fallback(process_names)

def _is_process_running_fallback(process_names: list) -> bool:
    """Fallback method to check running processes without psutil."""
    import subprocess
    
    try:
        if get_platform() == 'windows':
            # Use tasklist on Windows
            result = subprocess.run(['tasklist'], capture_output=True, text=True)
            output = result.stdout.lower()
        else:
            # Use ps on Unix-like systems
            result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
            output = result.stdout.lower()
        
        for process_name in process_names:
            if process_name.lower() in output:
                return True
        
        return False
    
    except (subprocess.SubprocessError, FileNotFoundError):
        # If we can't check, assume not running
        return False

def safe_remove_file(file_path: Union[str, Path]) -> bool:
    """Safely remove a file, handling errors gracefully."""
    try:
        Path(file_path).unlink()
        return True
    except (OSError, IOError):
        return False

def safe_remove_directory(dir_path: Union[str, Path]) -> bool:
    """Safely remove a directory and its contents."""
    import shutil
    
    try:
        shutil.rmtree(dir_path)
        return True
    except (OSError, IOError):
        return False

def create_directory(dir_path: Union[str, Path]) -> bool:
    """Create a directory, including parent directories."""
    try:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        return True
    except (OSError, IOError):
        return False