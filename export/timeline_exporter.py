from pathlib import Path
from typing import List, Optional
from loguru import logger
import opentimelineio as otio
from core.types import (
    EditSuggestion,
    EditSuggestionType,
    VideoMetadata,
    TimeRange,
    Timestamp,
)
from core.exceptions import ExportError
from config.settings import Settings


class TimelineExporter:
    """Exports edit suggestions to timeline formats."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize timeline exporter."""
        self.settings = settings
        self.output_settings = settings.output
    
    def create_otio_timeline(
        self,
        video_metadata: VideoMetadata,
        suggestions: List[EditSuggestion],
    ) -> otio.Timeline:
        """Create an OpenTimelineIO timeline from suggestions."""
        try:
            timeline = otio.Timeline(
                name="AIEditor Analysis",
                metadata={
                    "source_video": str(video_metadata.file_path),
                    "duration_seconds": video_metadata.duration_seconds,
                    "fps": video_metadata.fps,
                },
            )
            
            track = otio.Track(
                name="Video Analysis",
                kind=otio.TrackKind.Video,
            )
            
            sorted_suggestions = sorted(suggestions, key=lambda s: s.time_range.start)
            
            for suggestion in sorted_suggestions:
                clip = otio.Clip(
                    name=suggestion.suggestion_type.value,
                    source_range=otio.TimeRange(
                        start_time=otio.opentime.from_timecode(
                            self._seconds_to_timecode(suggestion.time_range.start, video_metadata.fps),
                            video_metadata.fps,
                        ),
                        duration=otio.opentime.from_timecode(
                            self._seconds_to_timecode(suggestion.time_range.duration, video_metadata.fps),
                            video_metadata.fps,
                        ),
                    ),
                    metadata={
                        "suggestion_type": suggestion.suggestion_type.value,
                        "confidence": suggestion.confidence,
                        "description": suggestion.description,
                        "reasoning": suggestion.reasoning,
                        "impact_level": suggestion.impact_level,
                    },
                )
                track.append(clip)
            
            timeline.append(track)
            logger.info(f"Created OTIO timeline with {len(suggestions)} suggestions")
            return timeline
            
        except Exception as e:
            logger.error(f"Failed to create OTIO timeline: {e}")
            raise ExportError(f"Failed to create timeline: {e}")
    
    @staticmethod
    def _seconds_to_timecode(seconds: float, fps: float) -> str:
        """Convert seconds to timecode format."""
        frames = int(seconds * fps)
        hours = frames // (int(fps) * 3600)
        remaining = frames % (int(fps) * 3600)
        minutes = remaining // (int(fps) * 60)
        remaining = remaining % (int(fps) * 60)
        secs = remaining // int(fps)
        frms = remaining % int(fps)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}:{frms:02d}"
    
    def export_to_xml(
        self,
        video_metadata: VideoMetadata,
        suggestions: List[EditSuggestion],
        output_path: Path,
    ) -> Path:
        """Export suggestions to XML (FCPXML format)."""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            timeline = self.create_otio_timeline(video_metadata, suggestions)
            otio.adapters.write_to_file(timeline, str(output_path))
            
            logger.info(f"Exported timeline to XML: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to export XML: {e}")
            raise ExportError(f"Failed to export XML: {e}")
    
    def export_to_json(
        self,
        video_metadata: VideoMetadata,
        suggestions: List[EditSuggestion],
        output_path: Path,
    ) -> Path:
        """Export suggestions to JSON format."""
        try:
            import json
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            export_data = {
                "video": {
                    "file_path": str(video_metadata.file_path),
                    "duration_seconds": video_metadata.duration_seconds,
                    "width": video_metadata.width,
                    "height": video_metadata.height,
                    "fps": video_metadata.fps,
                    "codec": video_metadata.codec,
                },
                "suggestions": [
                    {
                        "id": suggestion.suggestion_id,
                        "type": suggestion.suggestion_type.value,
                        "time_range": {
                            "start": suggestion.time_range.start,
                            "end": suggestion.time_range.end,
                            "duration": suggestion.time_range.duration,
                        },
                        "description": suggestion.description,
                        "confidence": suggestion.confidence,
                        "reasoning": suggestion.reasoning,
                        "impact_level": suggestion.impact_level,
                        "metadata": suggestion.metadata,
                    }
                    for suggestion in suggestions
                ],
            }
            
            with open(output_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"Exported suggestions to JSON: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to export JSON: {e}")
            raise ExportError(f"Failed to export JSON: {e}")