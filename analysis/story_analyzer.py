from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, field
from loguru import logger
from core.types import (
    SpeechSegment,
    EditSuggestionType,
    TimeRange,
    EditSuggestion,
    SpeakerRole,
)
from core.exceptions import AIEditorException


@dataclass
class StoryBeat:
    """Represents a meaningful moment in the story."""
    time_range: TimeRange
    beat_type: str
    description: str
    importance: float
    emotional_weight: float


class StoryAnalyzer:
    """Analyzes video content for storytelling structure and narrative arc."""
    
    def __init__(self) -> None:
        """Initialize story analyzer."""
        self.story_beats: List[StoryBeat] = []
        self.logger = logger
    
    def identify_hooks(
        self,
        segments: List[SpeechSegment],
        window_size: int = 3,
    ) -> List[StoryBeat]:
        """Identify hook moments at the beginning of segments."""
        try:
            hooks = []
            hook_indicators = [
                "imagine", "picture this", "so", "wait", "listen",
                "you won't believe", "check this out", "here's the thing",
                "let me tell you", "story", "happened", "discovered",
            ]
            
            for i in range(min(window_size, len(segments))):
                segment = segments[i]
                text_lower = segment.text.lower()
                
                hook_score = sum(
                    1 for indicator in hook_indicators
                    if indicator in text_lower
                )
                
                if hook_score > 0:
                    beat = StoryBeat(
                        time_range=segment.time_range,
                        beat_type="hook",
                        description=segment.text[:100],
                        importance=float(hook_score / len(hook_indicators)),
                        emotional_weight=0.8,
                    )
                    hooks.append(beat)
            
            self.logger.info(f"Identified {len(hooks)} hooks")
            return hooks
            
        except Exception as e:
            self.logger.error(f"Failed to identify hooks: {e}")
            return []
    
    def identify_obstacles(
        self,
        segments: List[SpeechSegment],
    ) -> List[StoryBeat]:
        """Identify obstacles or challenges mentioned in the narrative."""
        try:
            obstacles = []
            obstacle_keywords = [
                "problem", "challenge", "difficult", "struggle", "failed",
                "couldn't", "didn't work", "issue", "broke", "wrong",
                "stuck", "frustrated", "lost", "confused", "uncertain",
            ]
            
            for segment in segments:
                text_lower = segment.text.lower()
                obstacle_count = sum(
                    1 for keyword in obstacle_keywords
                    if keyword in text_lower
                )
                
                if obstacle_count > 0:
                    beat = StoryBeat(
                        time_range=segment.time_range,
                        beat_type="obstacle",
                        description=segment.text[:100],
                        importance=min(obstacle_count / len(obstacle_keywords), 1.0),
                        emotional_weight=0.6,
                    )
                    obstacles.append(beat)
            
            self.logger.info(f"Identified {len(obstacles)} obstacles")
            return obstacles
            
        except Exception as e:
            self.logger.error(f"Failed to identify obstacles: {e}")
            return []
    
    def identify_discoveries(
        self,
        segments: List[SpeechSegment],
    ) -> List[StoryBeat]:
        """Identify discovery or realization moments."""
        try:
            discoveries = []
            discovery_keywords = [
                "discovered", "realized", "found out", "learned", "understood",
                "turned out", "amazing", "incredible", "surprising", "then i",
                "and that's", "eureka", "breakthrough", "insight", "figured out",
            ]
            
            for segment in segments:
                text_lower = segment.text.lower()
                discovery_count = sum(
                    1 for keyword in discovery_keywords
                    if keyword in text_lower
                )
                
                if discovery_count > 0:
                    beat = StoryBeat(
                        time_range=segment.time_range,
                        beat_type="discovery",
                        description=segment.text[:100],
                        importance=min(discovery_count / len(discovery_keywords), 1.0),
                        emotional_weight=0.9,
                    )
                    discoveries.append(beat)
            
            self.logger.info(f"Identified {len(discoveries)} discoveries")
            return discoveries
            
        except Exception as e:
            self.logger.error(f"Failed to identify discoveries: {e}")
            return []
    
    def identify_emotional_moments(
        self,
        segments: List[SpeechSegment],
    ) -> List[StoryBeat]:
        """Identify emotionally significant moments."""
        try:
            emotional_moments = []
            emotional_keywords = {
                "high": ["happy", "excited", "proud", "accomplished", "love", "joy"],
                "low": ["sad", "frustrated", "angry", "disappointed", "scared"],
                "surprising": ["wow", "wait", "what", "no way", "seriously"],
            }
            
            for segment in segments:
                if not segment.emotion:
                    continue
                
                emotion = segment.emotion.lower()
                text_lower = segment.text.lower()
                
                intensity = 0.5
                if emotion in ["excited", "emphatic"]:
                    intensity = 0.9
                elif emotion in ["sad"]:
                    intensity = 0.8
                
                beat = StoryBeat(
                    time_range=segment.time_range,
                    beat_type="emotional",
                    description=f"Emotion: {emotion}",
                    importance=intensity,
                    emotional_weight=intensity,
                )
                emotional_moments.append(beat)
            
            self.logger.info(f"Identified {len(emotional_moments)} emotional moments")
            return emotional_moments
            
        except Exception as e:
            self.logger.error(f"Failed to identify emotional moments: {e}")
            return []
    
    def analyze_narrative_flow(
        self,
        segments: List[SpeechSegment],
    ) -> Tuple[float, str]:
        """Analyze overall narrative flow and structure."""
        try:
            if not segments:
                return 0.0, "no_content"
            
            hooks = self.identify_hooks(segments)
            obstacles = self.identify_obstacles(segments)
            discoveries = self.identify_discoveries(segments)
            emotional = self.identify_emotional_moments(segments)
            
            total_beats = len(hooks) + len(obstacles) + len(discoveries) + len(emotional)
            
            if len(hooks) > 0 and len(discoveries) > 0:
                structure_quality = 0.9
                structure_type = "hero_journey"
            elif len(emotional) > len(segments) * 0.3:
                structure_quality = 0.8
                structure_type = "emotional_arc"
            elif len(obstacles) > 0 and len(discoveries) > 0:
                structure_quality = 0.7
                structure_type = "problem_solution"
            elif total_beats > len(segments) * 0.2:
                structure_quality = 0.6
                structure_type = "structured"
            else:
                structure_quality = 0.3
                structure_type = "unstructured"
            
            self.logger.info(f"Narrative flow: {structure_type} (quality: {structure_quality})")
            return structure_quality, structure_type
            
        except Exception as e:
            self.logger.error(f"Failed to analyze narrative flow: {e}")
            return 0.0, "unknown"
    
    def identify_repetitive_content(
        self,
        segments: List[SpeechSegment],
        similarity_threshold: float = 0.6,
    ) -> List[Tuple[int, int, float]]:
        """Identify repeated phrases or concepts."""
        try:
            from difflib import SequenceMatcher
            
            repetitions = []
            
            for i in range(len(segments)):
                for j in range(i + 5, len(segments)):
                    words_i = segments[i].text.lower().split()
                    words_j = segments[j].text.lower().split()
                    
                    if len(words_i) < 3 or len(words_j) < 3:
                        continue
                    
                    matcher = SequenceMatcher(None, words_i, words_j)
                    ratio = matcher.ratio()
                    
                    if ratio >= similarity_threshold:
                        repetitions.append((i, j, ratio))
            
            self.logger.info(f"Identified {len(repetitions)} repetitions")
            return repetitions
            
        except Exception as e:
            self.logger.error(f"Failed to identify repetitions: {e}")
            return []
    
    def calculate_pacing_rhythm(
        self,
        segments: List[SpeechSegment],
        window_size: int = 5,
    ) -> List[Tuple[TimeRange, float]]:
        """Calculate pacing rhythm across the video."""
        try:
            pacing_scores = []
            
            for i in range(0, len(segments) - window_size, window_size):
                window = segments[i:i + window_size]
                
                total_words = sum(len(seg.text.split()) for seg in window)
                total_duration = window[-1].time_range.end - window[0].time_range.start
                
                if total_duration > 0:
                    pace = total_words / total_duration
                    pacing_scores.append((
                        TimeRange(window[0].time_range.start, window[-1].time_range.end),
                        float(pace),
                    ))
            
            self.logger.debug(f"Calculated pacing for {len(pacing_scores)} windows")
            return pacing_scores
            
        except Exception as e:
            self.logger.error(f"Failed to calculate pacing: {e}")
            return []