"""Core cleaning functionality for the reset tool."""

import json
import sqlite3
import logging
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional

try:
    from .config import Config
    from .backup import BackupManager
    from .utils import safe_remove_directory, safe_remove_file
except ImportError:
    from config import Config
    from backup import BackupManager
    from utils import safe_remove_directory, safe_remove_file

logger = logging.getLogger(__name__)

class CleanerEngine:
    """Main engine for cleaning application data."""
    
    def __init__(self, config: Config, dry_run: bool = False, verbose: bool = False):
        self.config = config
        self.dry_run = dry_run
        self.verbose = verbose
        self.backup_manager = BackupManager()
        
        # Clean up old backups
        retention_days = config.backup_options.get('retention_days', 30)
        self.backup_manager.cleanup_old_backups(retention_days)
    
    def clean_application(self, app_name: str, app_info: Dict[str, Any]) -> bool:
        """Clean data for a specific application."""
        app_path = Path(app_info['path'])
        
        if not app_path.exists():
            logger.error(f"Application path does not exist: {app_path}")
            return False
        
        logger.info(f"Starting cleanup for {app_info['display_name']}")
        
        try:
            # Phase 1: Modify telemetry IDs
            logger.info("Phase 1: Modifying telemetry IDs...")
            self._modify_telemetry(app_path, app_name)
            
            # Phase 2: Clean databases
            logger.info("Phase 2: Cleaning databases...")
            self._clean_databases(app_path, app_name)
            
            # Phase 3: Clean cache directories
            logger.info("Phase 3: Cleaning cache directories...")
            self._clean_cache_directories(app_path, app_name)
            
            logger.info(f"Successfully completed cleanup for {app_info['display_name']}")
            

            
            return True
        
        except Exception as e:
            logger.error(f"Error during cleanup of {app_info['display_name']}: {e}")
            return False
    

    
    def _modify_telemetry(self, app_path: Path, app_name: str):
        """Modify telemetry IDs in database and JSON files."""
        telemetry_keys = self.config.cleaning_options.get('telemetry_keys', [])
        session_keys = self.config.cleaning_options.get('session_keys', [])
        database_files = self.config.cleaning_options.get('database_files', [])
        
        # Find relevant files
        found_files = []
        
        # Search for database files
        for db_file in database_files:
            found_files.extend(app_path.rglob(db_file))
        
        # Search for common database extensions
        for ext in ['*.vscdb', '*.db', '*.sqlite', '*.sqlite3', '*.json']:
            found_files.extend(app_path.rglob(ext))
        
        logger.info(f"Found {len(found_files)} files to process for telemetry modification")
        
        for file_path in found_files:
            if not file_path.is_file():
                continue
            
            # Create backup
            backup_name = f"{app_name}_telemetry_{file_path.name}"
            self.backup_manager.create_backup(file_path, backup_name)
            
            # Process file based on extension
            if file_path.suffix.lower() in ['.vscdb', '.db', '.sqlite', '.sqlite3']:
                self._process_sqlite_file(file_path, telemetry_keys, session_keys)
            elif file_path.suffix.lower() == '.json':
                self._process_json_file(file_path, telemetry_keys, session_keys)
    
    def _process_sqlite_file(self, db_path: Path, telemetry_keys: List[str], session_keys: List[str]):
        """Process SQLite database file."""
        if self.dry_run:
            logger.info(f"[DRY RUN] Would process SQLite file: {db_path}")
            return
        
        try:
            # Generate new IDs
            new_machine_id = str(uuid.uuid4())
            new_session_id = str(uuid.uuid4())
            
            with sqlite3.connect(str(db_path)) as conn:
                cursor = conn.cursor()
                
                # Find tables that might contain key-value pairs
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                updated_keys = 0
                deleted_keys = 0
                
                for (table_name,) in tables:
                    if table_name.startswith('sqlite_'):
                        continue
                    
                    # Try to find key-value structure
                    try:
                        cursor.execute(f"PRAGMA table_info({table_name})")
                        columns = cursor.fetchall()
                        
                        # Look for key and value columns
                        key_col = None
                        value_col = None
                        
                        for col in columns:
                            col_name = col[1].lower()
                            if 'key' in col_name or 'name' in col_name:
                                key_col = col[1]
                            elif 'value' in col_name or 'data' in col_name:
                                value_col = col[1]
                        
                        if key_col and value_col:
                            # Update telemetry keys
                            for key in telemetry_keys:
                                value = new_session_id if 'session' in key.lower() else new_machine_id
                                cursor.execute(f"UPDATE {table_name} SET {value_col} = ? WHERE {key_col} = ?", 
                                             (value, key))
                                if cursor.rowcount > 0:
                                    updated_keys += cursor.rowcount
                            
                            # Delete session keys
                            for key in session_keys:
                                cursor.execute(f"DELETE FROM {table_name} WHERE {key_col} = ?", (key,))
                                if cursor.rowcount > 0:
                                    deleted_keys += cursor.rowcount
                    
                    except sqlite3.Error as e:
                        logger.debug(f"Error processing table {table_name}: {e}")
                        continue
                
                if updated_keys > 0 or deleted_keys > 0:
                    conn.execute("VACUUM")
                    logger.info(f"SQLite file processed: {db_path} (updated: {updated_keys}, deleted: {deleted_keys})")
        
        except Exception as e:
            logger.error(f"Error processing SQLite file {db_path}: {e}")
    
    def _process_json_file(self, json_path: Path, telemetry_keys: List[str], session_keys: List[str]):
        """Process JSON file."""
        if self.dry_run:
            logger.info(f"[DRY RUN] Would process JSON file: {json_path}")
            return
        
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, dict):
                return
            
            # Generate new IDs
            new_machine_id = str(uuid.uuid4())
            new_session_id = str(uuid.uuid4())
            
            modified = False
            updated_keys = 0
            deleted_keys = 0
            
            # Process telemetry keys
            for key in telemetry_keys:
                if key in data:
                    value = new_session_id if 'session' in key.lower() else new_machine_id
                    data[key] = value
                    modified = True
                    updated_keys += 1
            
            # Process session keys (delete them)
            for key in session_keys:
                if key in data:
                    del data[key]
                    modified = True
                    deleted_keys += 1
            
            # Process nested objects recursively
            def process_nested(obj):
                nonlocal modified, updated_keys, deleted_keys
                if isinstance(obj, dict):
                    for key in telemetry_keys:
                        if key in obj:
                            value = new_session_id if 'session' in key.lower() else new_machine_id
                            obj[key] = value
                            modified = True
                            updated_keys += 1
                    
                    for key in session_keys:
                        if key in obj:
                            del obj[key]
                            modified = True
                            deleted_keys += 1
                    
                    for value in obj.values():
                        if isinstance(value, (dict, list)):
                            process_nested(value)
                elif isinstance(obj, list):
                    for item in obj:
                        if isinstance(item, (dict, list)):
                            process_nested(item)
            
            process_nested(data)
            
            if modified:
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                logger.info(f"JSON file processed: {json_path} (updated: {updated_keys}, deleted: {deleted_keys})")
        
        except Exception as e:
            logger.error(f"Error processing JSON file {json_path}: {e}")
    
    def _clean_databases(self, app_path: Path, app_name: str):
        """Clean database files by removing user-related records."""
        keywords = self.config.cleaning_options.get('database_keywords', [])
        
        # Find database files
        db_files = []
        for ext in ['*.vscdb', '*.db', '*.sqlite', '*.sqlite3']:
            db_files.extend(app_path.rglob(ext))
        
        logger.info(f"Found {len(db_files)} database files to clean")
        
        for db_path in db_files:
            if not db_path.is_file() or 'backup' in str(db_path).lower():
                continue
            
            # Create backup
            backup_name = f"{app_name}_database_{db_path.name}"
            self.backup_manager.create_backup(db_path, backup_name)
            
            self._clean_sqlite_database(db_path, keywords)
    
    def _clean_sqlite_database(self, db_path: Path, keywords: List[str]):
        """Clean SQLite database by removing records containing keywords."""
        if self.dry_run:
            logger.info(f"[DRY RUN] Would clean database: {db_path}")
            return
        
        try:
            with sqlite3.connect(str(db_path)) as conn:
                cursor = conn.cursor()
                
                # Get all tables
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                tables = cursor.fetchall()
                
                cleaned_records = 0
                
                for (table_name,) in tables:
                    if table_name.startswith('sqlite_'):
                        continue
                    
                    try:
                        # Get table columns
                        cursor.execute(f"PRAGMA table_info({table_name})")
                        columns = cursor.fetchall()
                        
                        # Try to clean records containing keywords
                        for keyword in keywords:
                            for col in columns:
                                col_name = col[1]
                                try:
                                    cursor.execute(f"DELETE FROM {table_name} WHERE {col_name} LIKE ?", 
                                                 (f'%{keyword}%',))
                                    cleaned_records += cursor.rowcount
                                except sqlite3.Error:
                                    continue
                    
                    except sqlite3.Error as e:
                        logger.debug(f"Error cleaning table {table_name}: {e}")
                        continue
                
                if cleaned_records > 0:
                    conn.execute("VACUUM")
                    logger.info(f"Database cleaned: {db_path} ({cleaned_records} records removed)")
        
        except Exception as e:
            logger.error(f"Error cleaning database {db_path}: {e}")
    
    def _clean_cache_directories(self, app_path: Path, app_name: str):
        """Clean cache directories."""
        cache_dirs = self.config.cleaning_options.get('cache_directories', [])
        
        found_dirs = []
        for cache_dir_name in cache_dirs:
            # Handle nested paths like "User/workspaceStorage"
            if '/' in cache_dir_name:
                pattern = cache_dir_name
            else:
                pattern = f"**/{cache_dir_name}"
            
            found_dirs.extend(app_path.glob(pattern))
        
        logger.info(f"Found {len(found_dirs)} cache directories to clean")
        
        for cache_dir in found_dirs:
            if not cache_dir.is_dir():
                continue
            
            # Create backup
            backup_name = f"{app_name}_cache_{cache_dir.name}"
            self.backup_manager.create_backup(cache_dir, backup_name)
            
            # Clean directory contents
            if self.dry_run:
                logger.info(f"[DRY RUN] Would clean cache directory: {cache_dir}")
            else:
                self._clear_directory_contents(cache_dir)
    
    def _clear_directory_contents(self, directory: Path):
        """Clear all contents of a directory."""
        try:
            removed_files = 0
            removed_dirs = 0
            
            for item in directory.iterdir():
                if item.is_file():
                    if safe_remove_file(item):
                        removed_files += 1
                elif item.is_dir():
                    if safe_remove_directory(item):
                        removed_dirs += 1
            
            logger.info(f"Cleared cache directory: {directory} ({removed_files} files, {removed_dirs} dirs)")
        
        except Exception as e:
            logger.error(f"Error clearing directory {directory}: {e}")
    
    def get_backup_directory(self) -> Path:
        """Get the backup directory path."""
        return self.backup_manager.get_backup_directory()