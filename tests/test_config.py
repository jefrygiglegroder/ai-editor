"""Tests for configuration module."""
import pytest
from pathlib import Path
from config.settings import Settings, VideoSettings, AudioSettings


def test_settings_initialization() -> None:
    """Test settings can be initialized with defaults."""
    settings = Settings()
    assert settings.video is not None
    assert settings.audio is not None
    assert settings.processing is not None
    assert settings.models is not None
    assert settings.storage is not None
    assert settings.output is not None


def test_video_settings_defaults() -> None:
    """Test video settings have proper defaults."""
    video = VideoSettings()
    assert video.max_chunk_duration_seconds == 300
    assert video.frame_extraction_interval == 30
    assert video.target_fps == 24
    assert video.resolution_scale == 0.5
    assert video.codec == "h264"


def test_audio_settings_defaults() -> None:
    """Test audio settings have proper defaults."""
    audio = AudioSettings()
    assert audio.sample_rate == 16000
    assert audio.mono is True
    assert audio.bit_depth == 16
    assert audio.chunk_size == 4096


def test_settings_ensure_directories(tmp_path: Path) -> None:
    """Test that ensure_directories creates required directories."""
    settings = Settings()
    settings.storage.database_path = tmp_path / "test.db"
    settings.storage.cache_path = tmp_path / "cache"
    settings.storage.temp_path = tmp_path / "temp"
    settings.storage.project_path = tmp_path / "projects"
    
    settings.ensure_directories()
    
    assert settings.storage.cache_path.exists()
    assert settings.storage.temp_path.exists()
    assert settings.storage.project_path.exists()


def test_settings_save_and_load(tmp_path: Path) -> None:
    """Test saving and loading settings."""
    config_file = tmp_path / "config.yaml"
    
    settings = Settings()
    settings.save_to_file(config_file)
    
    assert config_file.exists()
    
    loaded_settings = Settings.load_from_file(config_file)
    assert loaded_settings.video.target_fps == settings.video.target_fps
    assert loaded_settings.audio.sample_rate == settings.audio.sample_rate