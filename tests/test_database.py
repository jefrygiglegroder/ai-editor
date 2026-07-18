"""Tests for database module."""
import pytest
from pathlib import Path
from core.types import VideoMetadata
from storage.database import DatabaseManager


def test_database_initialization(tmp_path: Path) -> None:
    """Test database initialization."""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    
    assert db_path.exists()


def test_add_video(test_database: DatabaseManager) -> None:
    """Test adding a video to database."""
    metadata = VideoMetadata(
        file_path=Path("test.mp4"),
        duration_seconds=100.0,
        width=1920,
        height=1080,
        fps=24.0,
        codec="h264",
        audio_codec="aac",
        sample_rate=48000,
        channels=2,
        bitrate_kbps=5000,
        file_size_mb=50.0,
    )
    
    video_id = test_database.add_video(metadata)
    assert video_id is not None
    assert len(video_id) > 0


def test_get_video(test_database: DatabaseManager) -> None:
    """Test retrieving a video from database."""
    metadata = VideoMetadata(
        file_path=Path("test.mp4"),
        duration_seconds=100.0,
        width=1920,
        height=1080,
        fps=24.0,
        codec="h264",
        audio_codec="aac",
        sample_rate=48000,
        channels=2,
        bitrate_kbps=5000,
        file_size_mb=50.0,
    )
    
    video_id = test_database.add_video(metadata)
    retrieved = test_database.get_video(video_id)
    
    assert retrieved is not None
    assert retrieved.id == video_id
    assert retrieved.duration_seconds == 100.0


def test_add_processing_job(test_database: DatabaseManager) -> None:
    """Test adding a processing job."""
    metadata = VideoMetadata(
        file_path=Path("test.mp4"),
        duration_seconds=100.0,
        width=1920,
        height=1080,
        fps=24.0,
        codec="h264",
        audio_codec="aac",
        sample_rate=48000,
        channels=2,
        bitrate_kbps=5000,
        file_size_mb=50.0,
    )
    
    video_id = test_database.add_video(metadata)
    job_id = test_database.add_processing_job(video_id, "test_job")
    
    assert job_id is not None
    assert len(job_id) > 0


def test_update_job_status(test_database: DatabaseManager) -> None:
    """Test updating job status."""
    from core.types import ProcessingStatus
    
    metadata = VideoMetadata(
        file_path=Path("test.mp4"),
        duration_seconds=100.0,
        width=1920,
        height=1080,
        fps=24.0,
        codec="h264",
        audio_codec="aac",
        sample_rate=48000,
        channels=2,
        bitrate_kbps=5000,
        file_size_mb=50.0,
    )
    
    video_id = test_database.add_video(metadata)
    job_id = test_database.add_processing_job(video_id, "test_job")
    
    test_database.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 50.0)
    test_database.update_job_status(job_id, ProcessingStatus.COMPLETED, 100.0)