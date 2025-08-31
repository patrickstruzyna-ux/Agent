"""Backup management for file system operations."""

import os
import shutil
import logging
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime
import json


class BackupManager:
    """Manages file and directory backups."""
    
    def __init__(self, backup_dir: Optional[str] = None):
        self._logger = logging.getLogger(__name__)
        
        if backup_dir:
            self._backup_dir = Path(backup_dir)
        else:
            # Default backup directory in user's home
            self._backup_dir = Path.home() / '.codemaster' / 'backups'
        
        # Ensure backup directory exists
        self._backup_dir.mkdir(parents=True, exist_ok=True)
        
        # Backup metadata file
        self._metadata_file = self._backup_dir / 'backup_metadata.json'
        self._metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict:
        """Load backup metadata from file."""
        try:
            if self._metadata_file.exists():
                with open(self._metadata_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self._logger.warning(f"Failed to load backup metadata: {e}")
        
        return {'backups': [], 'version': '1.0'}
    
    def _save_metadata(self) -> None:
        """Save backup metadata to file."""
        try:
            with open(self._metadata_file, 'w', encoding='utf-8') as f:
                json.dump(self._metadata, f, indent=2, default=str)
        except Exception as e:
            self._logger.error(f"Failed to save backup metadata: {e}")
    
    def create_backup(self, source_path: str, backup_name: Optional[str] = None) -> Optional[str]:
        """Create a backup of a file or directory."""
        try:
            source = Path(source_path)
            
            if not source.exists():
                self._logger.warning(f"Source path does not exist: {source_path}")
                return None
            
            # Generate backup name if not provided
            if backup_name is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_name = f"{source.name}_{timestamp}"
            
            # Create backup path
            backup_path = self._backup_dir / backup_name
            
            # Ensure unique backup name
            counter = 1
            original_backup_path = backup_path
            while backup_path.exists():
                backup_path = original_backup_path.with_name(f"{original_backup_path.name}_{counter}")
                counter += 1
            
            # Create backup
            if source.is_file():
                shutil.copy2(source, backup_path)
            elif source.is_dir():
                shutil.copytree(source, backup_path)
            else:
                self._logger.warning(f"Unsupported file type: {source_path}")
                return None
            
            # Record backup metadata
            backup_info = {
                'id': len(self._metadata['backups']) + 1,
                'source_path': str(source.absolute()),
                'backup_path': str(backup_path.absolute()),
                'backup_name': backup_path.name,
                'created_at': datetime.now().isoformat(),
                'size': self._get_size(backup_path),
                'type': 'file' if source.is_file() else 'directory'
            }
            
            self._metadata['backups'].append(backup_info)
            self._save_metadata()
            
            self._logger.info(f"Created backup: {source_path} -> {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            self._logger.error(f"Failed to create backup for {source_path}: {e}")
            return None
    
    def restore_backup(self, backup_id: int, restore_path: Optional[str] = None) -> bool:
        """Restore a backup by ID."""
        try:
            # Find backup by ID
            backup_info = None
            for backup in self._metadata['backups']:
                if backup['id'] == backup_id:
                    backup_info = backup
                    break
            
            if not backup_info:
                self._logger.error(f"Backup with ID {backup_id} not found")
                return False
            
            backup_path = Path(backup_info['backup_path'])
            
            if not backup_path.exists():
                self._logger.error(f"Backup file does not exist: {backup_path}")
                return False
            
            # Determine restore path
            if restore_path is None:
                restore_path = backup_info['source_path']
            
            restore_target = Path(restore_path)
            
            # Create backup of current file before restore
            if restore_target.exists():
                self.create_backup(str(restore_target), f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            # Ensure parent directory exists
            restore_target.parent.mkdir(parents=True, exist_ok=True)
            
            # Restore backup
            if backup_info['type'] == 'file':
                shutil.copy2(backup_path, restore_target)
            elif backup_info['type'] == 'directory':
                if restore_target.exists():
                    shutil.rmtree(restore_target)
                shutil.copytree(backup_path, restore_target)
            
            self._logger.info(f"Restored backup {backup_id}: {backup_path} -> {restore_target}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to restore backup {backup_id}: {e}")
            return False
    
    def list_backups(self, source_path: Optional[str] = None) -> List[Dict]:
        """List all backups or backups for a specific source path."""
        backups = self._metadata['backups']
        
        if source_path:
            source_abs = str(Path(source_path).absolute())
            backups = [b for b in backups if b['source_path'] == source_abs]
        
        # Sort by creation date (newest first)
        return sorted(backups, key=lambda x: x['created_at'], reverse=True)
    
    def delete_backup(self, backup_id: int) -> bool:
        """Delete a backup by ID."""
        try:
            # Find and remove backup from metadata
            backup_info = None
            for i, backup in enumerate(self._metadata['backups']):
                if backup['id'] == backup_id:
                    backup_info = self._metadata['backups'].pop(i)
                    break
            
            if not backup_info:
                self._logger.error(f"Backup with ID {backup_id} not found")
                return False
            
            # Delete backup file/directory
            backup_path = Path(backup_info['backup_path'])
            if backup_path.exists():
                if backup_path.is_file():
                    backup_path.unlink()
                elif backup_path.is_dir():
                    shutil.rmtree(backup_path)
            
            self._save_metadata()
            self._logger.info(f"Deleted backup {backup_id}: {backup_path}")
            return True
            
        except Exception as e:
            self._logger.error(f"Failed to delete backup {backup_id}: {e}")
            return False
    
    def cleanup_old_backups(self, max_age_days: int = 30, max_count: Optional[int] = None) -> int:
        """Clean up old backups based on age and/or count."""
        try:
            deleted_count = 0
            current_time = datetime.now()
            
            # Sort backups by creation date (oldest first)
            backups = sorted(self._metadata['backups'], key=lambda x: x['created_at'])
            
            for backup in backups[:]:
                created_at = datetime.fromisoformat(backup['created_at'])
                age_days = (current_time - created_at).days
                
                should_delete = False
                
                # Check age
                if age_days > max_age_days:
                    should_delete = True
                
                # Check count limit
                if max_count and len(self._metadata['backups']) > max_count:
                    should_delete = True
                
                if should_delete:
                    if self.delete_backup(backup['id']):
                        deleted_count += 1
            
            self._logger.info(f"Cleaned up {deleted_count} old backups")
            return deleted_count
            
        except Exception as e:
            self._logger.error(f"Failed to cleanup old backups: {e}")
            return 0
    
    def get_backup_info(self, backup_id: int) -> Optional[Dict]:
        """Get detailed information about a backup."""
        for backup in self._metadata['backups']:
            if backup['id'] == backup_id:
                return backup.copy()
        return None
    
    def _get_size(self, path: Path) -> int:
        """Get size of file or directory in bytes."""
        try:
            if path.is_file():
                return path.stat().st_size
            elif path.is_dir():
                total_size = 0
                for file_path in path.rglob('*'):
                    if file_path.is_file():
                        total_size += file_path.stat().st_size
                return total_size
        except Exception:
            pass
        return 0
    
    def get_total_backup_size(self) -> int:
        """Get total size of all backups in bytes."""
        total_size = 0
        for backup in self._metadata['backups']:
            total_size += backup.get('size', 0)
        return total_size
    
    def export_backup_list(self, output_file: str) -> bool:
        """Export backup list to a file."""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self._metadata, f, indent=2, default=str)
            return True
        except Exception as e:
            self._logger.error(f"Failed to export backup list: {e}")
            return False
    
    @property
    def backup_directory(self) -> str:
        """Get the backup directory path."""
        return str(self._backup_dir)
    
    @property
    def backup_count(self) -> int:
        """Get the number of backups."""
        return len(self._metadata['backups'])