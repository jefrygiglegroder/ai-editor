from pathlib import Path
from typing import Generator, List, Optional, Tuple
from loguru import logger
import uuid

from config.settings import Settings
from core.logging_config import LoggingConfig
from core.types import (
    VideoMetadata,
    ProcessingStatus,
    SpeechSegment,
    AudioAnalysis,
    EditSuggestion,
    SceneDetection,
)
from core.exceptions import AIEditorException, VideoProcessingError
from storage.database import DatabaseManager
from processing.video_processor import VideoProcessor
from processing.audio_processor import AudioProcessor
from processing.speech_processor import SpeechProcessor
from processing.vision_processor import VisionProcessor
from processing.scene_detector import SceneDetector
from analysis.story_analyzer import StoryAnalyzer
from analysis.pacing_analyzer import PacingAnalyzer
from suggestions.suggestion_engine import SuggestionEngine


class ProcessingPipeline:
    """Main processing pipeline orchestrating all analysis stages."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize processing pipeline."""
        self.settings = settings
        self.logger = logger
        
        self.db = DatabaseManager(settings.storage.database_path)
        self.video_processor = VideoProcessor(settings)
        self.audio_processor = AudioProcessor(settings)
        self.speech_processor = SpeechProcessor(settings)
        self.vision_processor = VisionProcessor(settings)
        self.scene_detector = SceneDetector(settings)
        self.story_analyzer = StoryAnalyzer()
        self.pacing_analyzer = PacingAnalyzer()
        self.suggestion_engine = SuggestionEngine()
    
    def process_video(self, video_path: Path) -> str:
        """Process a video file end-to-end."""
        try:
            self.logger.info(f"Starting video processing: {video_path}")
            
            if not video_path.exists():
                raise VideoProcessingError(f"Video file not found: {video_path}")
            
            metadata = self.video_processor.get_video_metadata(video_path)
            video_id = self.db.add_video(metadata)
            self.logger.info(f"Registered video: {video_id}")
            
            job_id = self.db.add_processing_job(video_id, "full_analysis")
            
            self._process_video_analysis(video_id, video_path, metadata, job_id)
            
            self.db.update_job_status(job_id, ProcessingStatus.COMPLETED, 100.0)
            self.logger.info(f"Video processing completed: {video_id}")
            
            return video_id
            
        except Exception as e:
            self.logger.error(f"Failed to process video: {e}")
            if 'job_id' in locals():
                self.db.update_job_status(job_id, ProcessingStatus.FAILED)
            raise
    
    def _process_video_analysis(
        self,
        video_id: str,
        video_path: Path,
        metadata: VideoMetadata,
        job_id: str,
    ) -> None:
        """Perform complete video analysis."""
        try:
            self.db.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 5.0)
            
            temp_dir = self.settings.storage.temp_path / video_id
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            audio_path = self._extract_audio(video_path, temp_dir, job_id)
            self.db.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 15.0)
            
            segments = self._transcribe_audio(audio_path, job_id)
            self.db.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 30.0)
            
            labeled_segments = self.speech_processor.detect_speaker_changes(segments)
            labeled_segments = self.speech_processor.detect_emotions(labeled_segments)
            
            audio_analyses = list(self.audio_processor.analyze_audio_chunks(
                *self.audio_processor.load_audio(audio_path)
            ))
            self.db.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 50.0)
            
            suggestions = self.suggestion_engine.generate_all_suggestions(
                labeled_segments,
                audio_analyses,
            )
            self.db.update_job_status(job_id, ProcessingStatus.IN_PROGRESS, 85.0)
            
            self._store_suggestions(video_id, suggestions)
            self.logger.info(f"Generated {len(suggestions)} suggestions for {video_id}")
            
        except Exception as e:
            self.logger.error(f"Analysis failed: {e}")
            raise
    
    def _extract_audio(
        self,
        video_path: Path,
        temp_dir: Path,
        job_id: str,
    ) -> Path:
        """Extract audio from video."""
        try:
            audio_path = temp_dir / "audio.mp3"
            self.video_processor.extract_audio(video_path, audio_path)
            return audio_path
        except Exception as e:
            self.logger.error(f"Audio extraction failed: {e}")
            raise
    
    def _transcribe_audio(
        self,
        audio_path: Path,
        job_id: str,
    ) -> List[SpeechSegment]:
        """Transcribe audio to text."""
        try:
            segments = list(self.speech_processor.transcribe_audio(audio_path))
            self.logger.info(f"Transcribed {len(segments)} speech segments")
            return segments
        except Exception as e:
            self.logger.error(f"Transcription failed: {e}")
            raise
    
    def _store_suggestions(
        self,
        video_id: str,
        suggestions: List[EditSuggestion],
    ) -> None:
        """Store suggestions in database."""
        try:
            for suggestion in suggestions:
                session = self.db.get_session()
                try:
                    from storage.database import EditSuggestionResult
                    
                    result = EditSuggestionResult(
                        id=str(uuid.uuid4()),
                        video_id=video_id,
                        suggestion_id=suggestion.suggestion_id,
                        start_time=suggestion.time_range.start,
                        end_time=suggestion.time_range.end,
                        suggestion_type=suggestion.suggestion_type.value,
                        description=suggestion.description,
                        confidence=suggestion.confidence,
                        reasoning=suggestion.reasoning,
                        impact_level=suggestion.impact_level,
                        metadata=suggestion.metadata,
                    )
                    session.add(result)
                    session.commit()
                except Exception as e:
                    session.rollback()
                    raise
                finally:
                    session.close()
            
            self.logger.info(f"Stored {len(suggestions)} suggestions in database")
            
        except Exception as e:
            self.logger.error(f"Failed to store suggestions: {e}")
            raise