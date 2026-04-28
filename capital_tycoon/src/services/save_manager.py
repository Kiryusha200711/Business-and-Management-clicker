"""Save/Load system for game state."""

import json
import os
from datetime import datetime
from typing import Optional, Dict, Any
import shutil

from ..core.state import GameState


class SaveManager:
    """Handles game save and load operations."""
    
    DEFAULT_SAVE_DIR = "saves"
    BACKUP_COUNT = 3
    
    @classmethod
    def save_game(cls, state: GameState, save_path: str) -> bool:
        """
        Save game state to file.
        
        Args:
            state: Current game state
            save_path: Path to save file
            
        Returns:
            True if save successful
        """
        try:
            # Ensure directory exists
            save_dir = os.path.dirname(save_path)
            if save_dir and not os.path.exists(save_dir):
                os.makedirs(save_dir)
            
            # Create backup if file exists
            if os.path.exists(save_path):
                cls._create_backup(save_path)
            
            # Serialize state
            data = state.to_dict()
            
            # Write to file
            with open(save_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Update last saved timestamp
            state.last_saved = datetime.now().isoformat()
            
            return True
            
        except Exception as e:
            print(f"Save error: {e}")
            return False
    
    @classmethod
    def load_game(cls, save_path: str) -> Optional[GameState]:
        """
        Load game state from file.
        
        Args:
            save_path: Path to save file
            
        Returns:
            GameState object or None if load failed
        """
        try:
            if not os.path.exists(save_path):
                print(f"Save file not found: {save_path}")
                return None
            
            with open(save_path, 'r') as f:
                data = json.load(f)
            
            # Check version compatibility
            save_version = data.get("save_version", "1.0.0")
            if not cls._is_version_compatible(save_version):
                print(f"Incompatible save version: {save_version}")
                return None
            
            # Deserialize state
            state = GameState.from_dict(data)
            
            return state
            
        except Exception as e:
            print(f"Load error: {e}")
            return None
    
    @classmethod
    def _create_backup(cls, save_path: str):
        """Create a backup of existing save file."""
        if not os.path.exists(save_path):
            return
        
        # Generate backup filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{save_path}.backup_{timestamp}"
        
        # Copy file
        shutil.copy2(save_path, backup_path)
        
        # Clean old backups
        cls._cleanup_old_backups(save_path)
    
    @classmethod
    def _cleanup_old_backups(cls, save_path: str):
        """Remove old backup files, keeping only recent ones."""
        base_name = os.path.basename(save_path)
        save_dir = os.path.dirname(save_path) or "."
        
        # Find all backups for this save
        backups = []
        for filename in os.listdir(save_dir):
            if filename.startswith(base_name + ".backup_"):
                full_path = os.path.join(save_dir, filename)
                backups.append((full_path, os.path.getmtime(full_path)))
        
        # Sort by modification time (newest first)
        backups.sort(key=lambda x: x[1], reverse=True)
        
        # Remove old backups beyond limit
        for backup_path, _ in backups[cls.BACKUP_COUNT:]:
            try:
                os.remove(backup_path)
            except Exception as e:
                print(f"Failed to remove old backup: {e}")
    
    @classmethod
    def _is_version_compatible(cls, save_version: str) -> bool:
        """Check if save version is compatible with current version."""
        # Simple version check - can be expanded for migration logic
        current_version = "1.0.0"
        
        try:
            save_parts = [int(x) for x in save_version.split(".")]
            current_parts = [int(x) for x in current_version.split(".")]
            
            # Major version must match
            if save_parts[0] != current_parts[0]:
                return False
            
            return True
            
        except (ValueError, IndexError):
            return False
    
    @classmethod
    def get_save_list(cls, save_dir: str = DEFAULT_SAVE_DIR) -> list[Dict[str, Any]]:
        """Get list of available save files."""
        saves = []
        
        if not os.path.exists(save_dir):
            return saves
        
        for filename in os.listdir(save_dir):
            if filename.endswith(".json") and not filename.startswith("."):
                full_path = os.path.join(save_dir, filename)
                
                try:
                    stat = os.stat(full_path)
                    
                    # Try to read metadata
                    with open(full_path, 'r') as f:
                        data = json.load(f)
                    
                    saves.append({
                        "filename": filename,
                        "path": full_path,
                        "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "size": stat.st_size,
                        "version": data.get("save_version", "unknown"),
                        "ticks_played": data.get("run", {}).get("ticks_played", 0),
                        "net_worth": data.get("run", {}).get("cash", 0),
                    })
                    
                except Exception as e:
                    print(f"Error reading save {filename}: {e}")
        
        # Sort by modification time (newest first)
        saves.sort(key=lambda x: x["modified"], reverse=True)
        
        return saves
    
    @classmethod
    def delete_save(cls, save_path: str) -> bool:
        """Delete a save file and its backups."""
        try:
            # Delete main file
            if os.path.exists(save_path):
                os.remove(save_path)
            
            # Delete backups
            base_name = os.path.basename(save_path)
            save_dir = os.path.dirname(save_path) or "."
            
            for filename in os.listdir(save_dir):
                if filename.startswith(base_name + ".backup_"):
                    os.remove(os.path.join(save_dir, filename))
            
            return True
            
        except Exception as e:
            print(f"Delete error: {e}")
            return False
    
    @classmethod
    def autosave(cls, state: GameState, save_dir: str = DEFAULT_SAVE_DIR) -> bool:
        """Perform an autosave."""
        if not os.path.exists(save_dir):
            os.makedirs(save_dir)
        
        save_path = os.path.join(save_dir, "autosave.json")
        return cls.save_game(state, save_path)
