"""Backup functionality for the reset tool."""

import shutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Union

try:
    from .utils import create_directory
except ImportError:
    from utils import create_directory

logger = logging.getLogger(__name__)

class BackupManager:
    """Manages backup operations for files and directories."""
    
    def __init__(self, backup_base_dir: Optional[Path] = None):
        if backup_base_dir is None:
            backup_base_dir = Path.home() / "CursorWindsurf_Advanced_Backups"
        
        self.backup_base_dir = backup_base_dir
        self._ensure_backup_directory()
    
    def _ensure_backup_directory(self):
        """Ensure the backup directory exists."""
        create_directory(self.backup_base_dir)
    
    def create_backup(self, source_path: Union[str, Path], backup_name: str) -> Optional[Path]:
        """Create a backup of the source path."""
        source_path = Path(source_path)
        
        if not source_path.exists():
            logger.warning(f"Source path does not exist: {source_path}")
            return None
        
        # Generate backup path with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_base_dir / f"{backup_name}_{timestamp}"
        
        try:
            if source_path.is_file():
                # Backup single file
                backup_path = backup_path.with_suffix(source_path.suffix)
                shutil.copy2(source_path, backup_path)
            else:
                # Backup directory
                try:
                    shutil.copytree(source_path, backup_path)
                except Exception:
                    # If copytree fails, try with dirs_exist_ok for Python 3.8+
                    try:
                        shutil.copytree(source_path, backup_path, dirs_exist_ok=True)
                    except TypeError:
                        # Fallback for older Python versions
                        import os
                        def copy_tree(src, dst):
                            if not os.path.exists(dst):
                                os.makedirs(dst)
                            for item in os.listdir(src):
                                src_item = os.path.join(src, item)
                                dst_item = os.path.join(dst, item)
                                if os.path.isdir(src_item):
                                    copy_tree(src_item, dst_item)
                                else:
                                    try:
                                        shutil.copy2(src_item, dst_item)
                                    except Exception:
                                        pass  # Skip files that can't be copied
                        copy_tree(str(source_path), str(backup_path))
            
            logger.info(f"Created backup: {backup_path}")
            return backup_path
        
        except Exception as e:
            logger.error(f"Failed to create backup of {source_path}: {e}")
            return None
    
    def get_backup_directory(self) -> Path:
        """Get the backup directory path."""
        return self.backup_base_dir
    
    def cleanup_old_backups(self, retention_days: int = 30):
        """Clean up old backups based on retention policy."""
        if retention_days <= 0:
            return
        
        from datetime import timedelta
        cutoff_time = datetime.now() - timedelta(days=retention_days)
        
        try:
            for backup_path in self.backup_base_dir.iterdir():
                if backup_path.is_file() or backup_path.is_dir():
                    # Check modification time
                    mod_time = datetime.fromtimestamp(backup_path.stat().st_mtime)
                    if mod_time < cutoff_time:
                        try:
                            if backup_path.is_file():
                                backup_path.unlink()
                            else:
                                shutil.rmtree(backup_path)
                            logger.info(f"Removed old backup: {backup_path}")
                        except Exception as e:
                            logger.warning(f"Failed to remove old backup {backup_path}: {e}")
        
        except Exception as e:
            logger.error(f"Error during backup cleanup: {e}")