from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
import yaml
import os
from loguru import logger


@dataclass
class VideoSettings:
    """Video processing configuration."""
    max_chunk_duration_seconds: int = 300
    frame_extraction_interval: int = 30
    target_fps: int = 24
    resolution_scale: float = 0.5
    codec: str = "h264"


@dataclass
class AudioSettings:
    """Audio processing configuration."""
    sample_rate: int = 16000
    mono: bool = True
    bit_depth: int = 16
    chunk_size: int = 4096


@dataclass
class ProcessingSettings:
    """Processing pipeline configuration."""
    max_workers: int = 4
    enable_gpu: bool = True
    cache_intermediate_results: bool = True
    resume_on_failure: bool = True
    verbose_logging: bool = False


@dataclass
class ModelSettings:
    """AI model configuration."""
    whisper_model_size: str = "base"
    yolo_model_size: str = "m"
    clip_model_name: str = "ViT-B/32"
    device: str = "cuda"
    precision: str = "fp32"


@dataclass
class StorageSettings:
    """Storage and database configuration."""
    database_path: Path = field(default_factory=lambda: Path("data/aieditor.db"))
    cache_path: Path = field(default_factory=lambda: Path("data/cache"))
    temp_path: Path = field(default_factory=lambda: Path("data/temp"))
    project_path: Path = field(default_factory=lambda: Path("projects"))
    max_cache_size_gb: float = 50.0


@dataclass
class OutputSettings:
    """Output and export configuration."""
    export_format: str = "xml"
    timeline_format: str = "otio"
    framerate: float = 24.0
    preserve_original_audio: bool = True


@dataclass
class Settings:
    """Main application settings configuration."""
    video: VideoSettings = field(default_factory=VideoSettings)
    audio: AudioSettings = field(default_factory=AudioSettings)
    processing: ProcessingSettings = field(default_factory=ProcessingSettings)
    models: ModelSettings = field(default_factory=ModelSettings)
    storage: StorageSettings = field(default_factory=StorageSettings)
    output: OutputSettings = field(default_factory=OutputSettings)
    
    @classmethod
    def load_from_file(cls, config_path: Path) -> "Settings":
        """Load settings from YAML configuration file."""
        if not config_path.exists():
            logger.warning(f"Config file not found at {config_path}, using defaults")
            return cls()
        
        try:
            with open(config_path, 'r') as f:
                config_dict = yaml.safe_load(f) or {}
            return cls._from_dict(config_dict)
        except Exception as e:
            logger.error(f"Failed to load config: {e}, using defaults")
            return cls()
    
    @classmethod
    def _from_dict(cls, data: dict) -> "Settings":
        """Construct Settings from dictionary."""
        return cls(
            video=VideoSettings(**data.get("video", {})),
            audio=AudioSettings(**data.get("audio", {})),
            processing=ProcessingSettings(**data.get("processing", {})),
            models=ModelSettings(**data.get("models", {})),
            storage=StorageSettings(**data.get("storage", {})),
            output=OutputSettings(**data.get("output", {}))
        )
    
    def save_to_file(self, config_path: Path) -> None:
        """Save settings to YAML configuration file."""
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_dict = {
            "video": self.video.__dict__,
            "audio": self.audio.__dict__,
            "processing": self.processing.__dict__,
            "models": self.models.__dict__,
            "storage": {
                **self.storage.__dict__,
                "database_path": str(self.storage.database_path),
                "cache_path": str(self.storage.cache_path),
                "temp_path": str(self.storage.temp_path),
                "project_path": str(self.storage.project_path),
            },
            "output": self.output.__dict__,
        }
        try:
            with open(config_path, 'w') as f:
                yaml.dump(config_dict, f, default_flow_style=False)
            logger.info(f"Settings saved to {config_path}")
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
    
    def ensure_directories(self) -> None:
        """Ensure all required directories exist."""
        for path in [
            self.storage.database_path.parent,
            self.storage.cache_path,
            self.storage.temp_path,
            self.storage.project_path,
        ]:
            path.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Ensured directory exists: {path}")