from pathlib import Path
from sqlalchemy import create_engine, Column, String, Float, Integer, Boolean, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
from loguru import logger
from typing import Optional, List, Generator
from core.exceptions import DatabaseError
from core.types import ProcessingStatus

Base = declarative_base()


class VideoFile(Base):
    """ORM model for video files."""
    __tablename__ = "video_files"
    
    id = Column(String, primary_key=True)
    file_path = Column(String, nullable=False, unique=True)
    duration_seconds = Column(Float, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    fps = Column(Float, nullable=False)
    codec = Column(String, nullable=False)
    audio_codec = Column(String, nullable=False)
    sample_rate = Column(Integer, nullable=False)
    channels = Column(Integer, nullable=False)
    bitrate_kbps = Column(Integer, nullable=False)
    file_size_mb = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class ProcessingJob(Base):
    """ORM model for processing jobs."""
    __tablename__ = "processing_jobs"
    
    id = Column(String, primary_key=True)
    video_id = Column(String, nullable=False)
    job_type = Column(String, nullable=False)
    status = Column(String, default=ProcessingStatus.PENDING.value, nullable=False)
    progress_percent = Column(Float, default=0.0, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class SceneDetectionResult(Base):
    """ORM model for scene detection results."""
    __tablename__ = "scene_detections"
    
    id = Column(String, primary_key=True)
    video_id = Column(String, nullable=False)
    scene_id = Column(String, nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    shot_type = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    motion_level = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class SpeechSegmentResult(Base):
    """ORM model for speech segments."""
    __tablename__ = "speech_segments"
    
    id = Column(String, primary_key=True)
    video_id = Column(String, nullable=False)
    segment_id = Column(String, nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    text = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)
    speaker_id = Column(String, nullable=True)
    speaker_role = Column(String, nullable=False)
    language = Column(String, nullable=False)
    emotion = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class AudioAnalysisResult(Base):
    """ORM model for audio analysis results."""
    __tablename__ = "audio_analysis"
    
    id = Column(String, primary_key=True)
    video_id = Column(String, nullable=False)
    segment_id = Column(String, nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    is_silent = Column(Boolean, nullable=False)
    is_ambient = Column(Boolean, nullable=False)
    sound_type = Column(String, nullable=False)
    energy_level = Column(Float, nullable=False)
    frequency_peaks = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class EditSuggestionResult(Base):
    """ORM model for edit suggestions."""
    __tablename__ = "edit_suggestions"
    
    id = Column(String, primary_key=True)
    video_id = Column(String, nullable=False)
    suggestion_id = Column(String, nullable=False)
    start_time = Column(Float, nullable=False)
    end_time = Column(Float, nullable=False)
    suggestion_type = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)
    reasoning = Column(Text, nullable=False)
    impact_level = Column(String, nullable=False)
    metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class DatabaseManager:
    """Manages database connections and operations."""
    
    def __init__(self, database_path: Path) -> None:
        """Initialize database manager."""
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        
        connection_string = f"sqlite:///{self.database_path}"
        self.engine = create_engine(connection_string, echo=False)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        try:
            Base.metadata.create_all(self.engine)
            logger.info(f"Database initialized at {database_path}")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise DatabaseError(f"Failed to initialize database: {e}")
    
    def get_session(self) -> Session:
        """Get a new database session."""
        try:
            return self.SessionLocal()
        except Exception as e:
            logger.error(f"Failed to create database session: {e}")
            raise DatabaseError(f"Failed to create session: {e}")
    
    def add_video(self, video_metadata) -> str:
        """Add a video file to the database."""
        from core.types import VideoMetadata
        import uuid
        
        session = self.get_session()
        try:
            video_id = str(uuid.uuid4())
            video = VideoFile(
                id=video_id,
                file_path=str(video_metadata.file_path),
                duration_seconds=video_metadata.duration_seconds,
                width=video_metadata.width,
                height=video_metadata.height,
                fps=video_metadata.fps,
                codec=video_metadata.codec,
                audio_codec=video_metadata.audio_codec,
                sample_rate=video_metadata.sample_rate,
                channels=video_metadata.channels,
                bitrate_kbps=video_metadata.bitrate_kbps,
                file_size_mb=video_metadata.file_size_mb,
            )
            session.add(video)
            session.commit()
            logger.info(f"Added video to database: {video_id}")
            return video_id
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to add video: {e}")
            raise DatabaseError(f"Failed to add video: {e}")
        finally:
            session.close()
    
    def get_video(self, video_id: str) -> Optional[VideoFile]:
        """Get a video by ID."""
        session = self.get_session()
        try:
            return session.query(VideoFile).filter(VideoFile.id == video_id).first()
        except Exception as e:
            logger.error(f"Failed to get video: {e}")
            raise DatabaseError(f"Failed to get video: {e}")
        finally:
            session.close()
    
    def add_processing_job(self, video_id: str, job_type: str) -> str:
        """Create a new processing job."""
        import uuid
        
        session = self.get_session()
        try:
            job_id = str(uuid.uuid4())
            job = ProcessingJob(
                id=job_id,
                video_id=video_id,
                job_type=job_type,
                status=ProcessingStatus.PENDING.value,
            )
            session.add(job)
            session.commit()
            logger.info(f"Created processing job: {job_id}")
            return job_id
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to create processing job: {e}")
            raise DatabaseError(f"Failed to create job: {e}")
        finally:
            session.close()
    
    def update_job_status(self, job_id: str, status: ProcessingStatus, progress: float = 0.0) -> None:
        """Update processing job status."""
        session = self.get_session()
        try:
            job = session.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
            if not job:
                raise DatabaseError(f"Job not found: {job_id}")
            
            job.status = status.value
            job.progress_percent = progress
            if status == ProcessingStatus.IN_PROGRESS and not job.started_at:
                job.started_at = datetime.utcnow()
            elif status == ProcessingStatus.COMPLETED:
                job.completed_at = datetime.utcnow()
            
            session.commit()
            logger.debug(f"Updated job {job_id} status to {status.value}")
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to update job status: {e}")
            raise DatabaseError(f"Failed to update job: {e}")
        finally:
            session.close()
    
    def add_scene_detection(self, video_id: str, scene_detection) -> str:
        """Add scene detection result."""
        import uuid
        
        session = self.get_session()
        try:
            result_id = str(uuid.uuid4())
            result = SceneDetectionResult(
                id=result_id,
                video_id=video_id,
                scene_id=scene_detection.scene_id,
                start_time=scene_detection.time_range.start,
                end_time=scene_detection.time_range.end,
                shot_type=scene_detection.shot_type,
                confidence=scene_detection.confidence,
                motion_level=scene_detection.motion_level,
            )
            session.add(result)
            session.commit()
            return result_id
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to add scene detection: {e}")
            raise DatabaseError(f"Failed to add scene detection: {e}")
        finally:
            session.close()
    
    def get_scene_detections(self, video_id: str) -> List[SceneDetectionResult]:
        """Get all scene detections for a video."""
        session = self.get_session()
        try:
            return session.query(SceneDetectionResult).filter(
                SceneDetectionResult.video_id == video_id
            ).all()
        except Exception as e:
            logger.error(f"Failed to get scene detections: {e}")
            raise DatabaseError(f"Failed to get detections: {e}")
        finally:
            session.close()