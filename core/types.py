from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import timedelta
import uuid


class ProcessingStatus(str, Enum):
    """Status of a processing task."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class EditSuggestionType(str, Enum):
    """Types of edit suggestions."""
    REMOVE_SILENCE = "remove_silence"
    REMOVE_REPETITION = "remove_repetition"
    ADD_BROLL = "add_broll"
    IMPROVE_PACING = "improve_pacing"
    PRESERVE_SILENCE = "preserve_silence"
    PRESERVE_AMBIENT = "preserve_ambient"
    SUGGEST_ZOOM = "suggest_zoom"
    EMOTIONAL_MOMENT = "emotional_moment"
    HOOK = "hook"
    LEAVE_UNTOUCHED = "leave_untouched"


class SpeakerRole(str, Enum):
    """Role of a speaker in the video."""
    PRIMARY = "primary"
    SECONDARY = "secondary"
    BACKGROUND = "background"
    UNKNOWN = "unknown"


@dataclass
class TimeRange:
    """Represents a time range in seconds."""
    start: float
    end: float
    
    @property
    def duration(self) -> float:
        """Duration of the range in seconds."""
        return self.end - self.start
    
    def overlaps(self, other: "TimeRange") -> bool:
        """Check if this range overlaps with another."""
        return self.start < other.end and self.end > other.start
    
    def contains(self, time: float) -> bool:
        """Check if time is within this range."""
        return self.start <= time <= self.end


@dataclass
class Timestamp:
    """Human-readable timestamp representation."""
    hours: int
    minutes: int
    seconds: int
    milliseconds: int = 0
    
    @classmethod
    def from_seconds(cls, seconds: float) -> "Timestamp":
        """Create timestamp from seconds."""
        total_ms = int(seconds * 1000)
        hours = total_ms // 3600000
        remaining = total_ms % 3600000
        minutes = remaining // 60000
        remaining = remaining % 60000
        secs = remaining // 1000
        ms = remaining % 1000
        return cls(hours, minutes, secs, ms)
    
    def to_seconds(self) -> float:
        """Convert to seconds."""
        return self.hours * 3600 + self.minutes * 60 + self.seconds + self.milliseconds / 1000
    
    def __str__(self) -> str:
        """String representation: HH:MM:SS.mmm"""
        return f"{self.hours:02d}:{self.minutes:02d}:{self.seconds:02d}.{self.milliseconds:03d}"


@dataclass
class VideoMetadata:
    """Metadata about a video file."""
    file_path: Path
    duration_seconds: float
    width: int
    height: int
    fps: float
    codec: str
    audio_codec: str
    sample_rate: int
    channels: int
    bitrate_kbps: int
    file_size_mb: float


@dataclass
class SceneDetection:
    """Result of scene detection."""
    scene_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    time_range: TimeRange = field(default_factory=lambda: TimeRange(0, 0))
    shot_type: str = "unknown"
    confidence: float = 0.0
    motion_level: float = 0.0


@dataclass
class SpeechSegment:
    """Detected speech segment."""
    segment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    time_range: TimeRange = field(default_factory=lambda: TimeRange(0, 0))
    text: str = ""
    confidence: float = 0.0
    speaker_id: Optional[str] = None
    speaker_role: SpeakerRole = SpeakerRole.UNKNOWN
    language: str = "en"
    emotion: Optional[str] = None


@dataclass
class AudioAnalysis:
    """Audio analysis results."""
    segment_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    time_range: TimeRange = field(default_factory=lambda: TimeRange(0, 0))
    is_silent: bool = False
    is_ambient: bool = False
    sound_type: str = "unknown"
    energy_level: float = 0.0
    frequency_peaks: List[float] = field(default_factory=list)


@dataclass
class ObjectDetection:
    """Detected object in frame."""
    object_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    frame_number: int = 0
    class_name: str = ""
    confidence: float = 0.0
    bounding_box: tuple = field(default_factory=tuple)


@dataclass
class EditSuggestion:
    """Suggestion for editing the video."""
    suggestion_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    time_range: TimeRange = field(default_factory=lambda: TimeRange(0, 0))
    suggestion_type: EditSuggestionType = EditSuggestionType.LEAVE_UNTOUCHED
    description: str = ""
    confidence: float = 0.0
    reasoning: str = ""
    impact_level: str = "low"
    metadata: Dict[str, Any] = field(default_factory=dict)