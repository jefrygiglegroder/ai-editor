from typing import List, Tuple, Optional
from dataclasses import dataclass
from loguru import logger
from core.types import (
    TimeRange,
    SpeechSegment,
    AudioAnalysis,
    SceneDetection,
)
from core.exceptions import AIEditorException


@dataclass
class PacingIssue:
    """Represents a pacing problem."""
    time_range: TimeRange
    issue_type: str
    severity: float
    description: str


class PacingAnalyzer:
    """Analyzes video pacing and identifies timing issues."""
    
    def __init__(self) -> None:
        """Initialize pacing analyzer."""
        self.logger = logger
    
    def identify_dead_air(
        self,
        audio_analyses: List[AudioAnalysis],
        silence_threshold_seconds: float = 2.0,
    ) -> List[PacingIssue]:
        """Identify extended dead air/silence."""
        try:
            dead_air_issues = []
            current_silence: Optional[AudioAnalysis] = None
            silence_duration = 0.0
            
            for analysis in audio_analyses:
                if analysis.is_silent:
                    if current_silence is None:
                        current_silence = analysis
                        silence_duration = analysis.time_range.duration
                    else:
                        silence_duration += analysis.time_range.duration
                else:
                    if current_silence and silence_duration > silence_threshold_seconds:
                        issue = PacingIssue(
                            time_range=TimeRange(
                                start=current_silence.time_range.start,
                                end=current_silence.time_range.start + silence_duration,
                            ),
                            issue_type="dead_air",
                            severity=min(silence_duration / 5.0, 1.0),
                            description=f"{silence_duration:.1f}s of dead air",
                        )
                        dead_air_issues.append(issue)
                    
                    current_silence = None
                    silence_duration = 0.0
            
            if current_silence and silence_duration > silence_threshold_seconds:
                issue = PacingIssue(
                    time_range=TimeRange(
                        start=current_silence.time_range.start,
                        end=current_silence.time_range.start + silence_duration,
                    ),
                    issue_type="dead_air",
                    severity=min(silence_duration / 5.0, 1.0),
                    description=f"{silence_duration:.1f}s of dead air",
                )
                dead_air_issues.append(issue)
            
            self.logger.info(f"Identified {len(dead_air_issues)} dead air segments")
            return dead_air_issues
            
        except Exception as e:
            self.logger.error(f"Failed to identify dead air: {e}")
            return []
    
    def identify_slow_sections(
        self,
        segments: List[SpeechSegment],
        window_size: int = 10,
        threshold_wps: float = 1.5,
    ) -> List[PacingIssue]:
        """Identify sections with slow pacing."""
        try:
            slow_sections = []
            
            for i in range(0, len(segments) - window_size, window_size // 2):
                window = segments[i:i + window_size]
                
                total_words = sum(len(seg.text.split()) for seg in window)
                total_duration = window[-1].time_range.end - window[0].time_range.start
                
                if total_duration > 0:
                    words_per_second = total_words / total_duration
                    
                    if words_per_second < threshold_wps:
                        issue = PacingIssue(
                            time_range=TimeRange(
                                start=window[0].time_range.start,
                                end=window[-1].time_range.end,
                            ),
                            issue_type="slow_pacing",
                            severity=1.0 - (words_per_second / threshold_wps),
                            description=f"Slow pacing: {words_per_second:.1f} words/sec",
                        )
                        slow_sections.append(issue)
            
            self.logger.info(f"Identified {len(slow_sections)} slow sections")
            return slow_sections
            
        except Exception as e:
            self.logger.error(f"Failed to identify slow sections: {e}")
            return []
    
    def identify_fast_sections(
        self,
        segments: List[SpeechSegment],
        window_size: int = 10,
        threshold_wps: float = 4.0,
    ) -> List[PacingIssue]:
        """Identify sections with fast pacing."""
        try:
            fast_sections = []
            
            for i in range(0, len(segments) - window_size, window_size // 2):
                window = segments[i:i + window_size]
                
                total_words = sum(len(seg.text.split()) for seg in window)
                total_duration = window[-1].time_range.end - window[0].time_range.start
                
                if total_duration > 0:
                    words_per_second = total_words / total_duration
                    
                    if words_per_second > threshold_wps:
                        issue = PacingIssue(
                            time_range=TimeRange(
                                start=window[0].time_range.start,
                                end=window[-1].time_range.end,
                            ),
                            issue_type="fast_pacing",
                            severity=(words_per_second - threshold_wps) / threshold_wps,
                            description=f"Fast pacing: {words_per_second:.1f} words/sec",
                        )
                        fast_sections.append(issue)
            
            self.logger.info(f"Identified {len(fast_sections)} fast sections")
            return fast_sections
            
        except Exception as e:
            self.logger.error(f"Failed to identify fast sections: {e}")
            return []
    
    def identify_monotonous_visuals(
        self,
        motion_analysis: List[Tuple[int, float]],
        threshold: float = 1.0,
        min_duration_frames: int = 60,
    ) -> List[PacingIssue]:
        """Identify monotonous visual sections with little motion."""
        try:
            monotonous = []
            start_idx = None
            low_motion_count = 0
            
            for idx, (frame_num, motion_level) in enumerate(motion_analysis):
                if motion_level < threshold:
                    if start_idx is None:
                        start_idx = idx
                    low_motion_count += 1
                else:
                    if start_idx is not None and low_motion_count >= min_duration_frames:
                        issue = PacingIssue(
                            time_range=TimeRange(
                                start=float(motion_analysis[start_idx][0]),
                                end=float(frame_num),
                            ),
                            issue_type="visual_monotony",
                            severity=1.0 - (motion_level / threshold),
                            description=f"Monotonous visuals: {low_motion_count} frames",
                        )
                        monotonous.append(issue)
                    
                    start_idx = None
                    low_motion_count = 0
            
            if start_idx is not None and low_motion_count >= min_duration_frames:
                last_frame = motion_analysis[-1][0] if motion_analysis else 0
                issue = PacingIssue(
                    time_range=TimeRange(
                        start=float(motion_analysis[start_idx][0]),
                        end=float(last_frame),
                    ),
                    issue_type="visual_monotony",
                    severity=1.0,
                    description=f"Monotonous visuals: {low_motion_count} frames",
                )
                monotonous.append(issue)
            
            self.logger.info(f"Identified {len(monotonous)} monotonous visual sections")
            return monotonous
            
        except Exception as e:
            self.logger.error(f"Failed to identify monotonous visuals: {e}")
            return []
    
    def calculate_pacing_consistency(
        self,
        segments: List[SpeechSegment],
    ) -> float:
        """Calculate how consistent the pacing is across the video."""
        try:
            if len(segments) < 5:
                return 1.0
            
            pacing_values = []
            window_size = min(5, len(segments) // 4)
            
            for i in range(0, len(segments) - window_size, window_size):
                window = segments[i:i + window_size]
                total_words = sum(len(seg.text.split()) for seg in window)
                total_duration = window[-1].time_range.end - window[0].time_range.start
                
                if total_duration > 0:
                    pacing_values.append(total_words / total_duration)
            
            if not pacing_values or len(pacing_values) < 2:
                return 1.0
            
            import numpy as np
            pacing_array = np.array(pacing_values)
            consistency = 1.0 - (np.std(pacing_array) / np.mean(pacing_array))
            
            return float(max(0.0, consistency))
            
        except Exception as e:
            self.logger.error(f"Failed to calculate pacing consistency: {e}")
            return 0.5