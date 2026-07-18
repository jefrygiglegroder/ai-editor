from typing import List, Optional, Tuple
from loguru import logger
from core.types import (
    EditSuggestion,
    EditSuggestionType,
    TimeRange,
    SpeechSegment,
    AudioAnalysis,
    ObjectDetection,
    SceneDetection,
)
from core.exceptions import AIEditorException
from analysis.story_analyzer import StoryAnalyzer
from analysis.pacing_analyzer import PacingAnalyzer, PacingIssue


class SuggestionEngine:
    """Generates edit suggestions based on analysis results."""
    
    def __init__(self) -> None:
        """Initialize suggestion engine."""
        self.story_analyzer = StoryAnalyzer()
        self.pacing_analyzer = PacingAnalyzer()
        self.logger = logger
    
    def suggest_remove_silence(
        self,
        audio_analyses: List[AudioAnalysis],
        threshold_seconds: float = 3.0,
    ) -> List[EditSuggestion]:
        """Suggest removing extended silence."""
        suggestions = []
        
        try:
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
                    if current_silence and silence_duration > threshold_seconds:
                        suggestion = EditSuggestion(
                            time_range=TimeRange(
                                start=current_silence.time_range.start,
                                end=current_silence.time_range.start + silence_duration,
                            ),
                            suggestion_type=EditSuggestionType.REMOVE_SILENCE,
                            description=f"Remove {silence_duration:.1f}s of silence",
                            confidence=min(silence_duration / 5.0, 1.0),
                            reasoning="Dead air reduces engagement and pacing",
                            impact_level="medium",
                        )
                        suggestions.append(suggestion)
                    
                    current_silence = None
                    silence_duration = 0.0
            
            self.logger.info(f"Generated {len(suggestions)} remove-silence suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest remove silence: {e}")
            return []
    
    def suggest_remove_repetition(
        self,
        segments: List[SpeechSegment],
    ) -> List[EditSuggestion]:
        """Suggest removing repetitive content."""
        suggestions = []
        
        try:
            repetitions = self.story_analyzer.identify_repetitive_content(segments)
            
            for seg_i, seg_j, similarity in repetitions:
                if similarity > 0.75:
                    suggestion = EditSuggestion(
                        time_range=segments[seg_j].time_range,
                        suggestion_type=EditSuggestionType.REMOVE_REPETITION,
                        description=f"Remove repetitive explanation (repeated from {segments[seg_i].time_range.start:.1f}s)",
                        confidence=similarity,
                        reasoning="Redundant explanation reduces clarity and pacing",
                        impact_level="low",
                        metadata={"repeated_from": segments[seg_i].time_range.start},
                    )
                    suggestions.append(suggestion)
            
            self.logger.info(f"Generated {len(suggestions)} remove-repetition suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest remove repetition: {e}")
            return []
    
    def suggest_preserve_silence(
        self,
        audio_analyses: List[AudioAnalysis],
    ) -> List[EditSuggestion]:
        """Suggest preserving meaningful silence."""
        suggestions = []
        
        try:
            for analysis in audio_analyses:
                if analysis.is_silent and analysis.time_range.duration < 2.0:
                    if analysis.time_range.duration > 0.5:
                        suggestion = EditSuggestion(
                            time_range=analysis.time_range,
                            suggestion_type=EditSuggestionType.PRESERVE_SILENCE,
                            description=f"Preserve {analysis.time_range.duration:.1f}s meaningful silence",
                            confidence=0.8,
                            reasoning="Natural pauses are essential for comprehension and emotional impact",
                            impact_level="high",
                        )
                        suggestions.append(suggestion)
            
            self.logger.info(f"Generated {len(suggestions)} preserve-silence suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest preserve silence: {e}")
            return []
    
    def suggest_improve_pacing(
        self,
        segments: List[SpeechSegment],
    ) -> List[EditSuggestion]:
        """Suggest pacing improvements."""
        suggestions = []
        
        try:
            slow_sections = self.pacing_analyzer.identify_slow_sections(segments)
            
            for issue in slow_sections:
                if issue.severity > 0.3:
                    suggestion = EditSuggestion(
                        time_range=issue.time_range,
                        suggestion_type=EditSuggestionType.IMPROVE_PACING,
                        description=f"Improve pacing (currently slow at {issue.description})",
                        confidence=issue.severity,
                        reasoning="Improve viewer engagement by tightening pacing",
                        impact_level="medium",
                    )
                    suggestions.append(suggestion)
            
            self.logger.info(f"Generated {len(suggestions)} improve-pacing suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest improve pacing: {e}")
            return []
    
    def suggest_preserve_ambient(
        self,
        audio_analyses: List[AudioAnalysis],
    ) -> List[EditSuggestion]:
        """Suggest preserving ambient sounds."""
        suggestions = []
        
        try:
            for analysis in audio_analyses:
                if analysis.is_ambient and not analysis.is_silent:
                    suggestion = EditSuggestion(
                        time_range=analysis.time_range,
                        suggestion_type=EditSuggestionType.PRESERVE_AMBIENT,
                        description=f"Keep ambient sound ({analysis.sound_type})",
                        confidence=0.8,
                        reasoning="Ambient sound adds realism and maintains immersion",
                        impact_level="low",
                    )
                    suggestions.append(suggestion)
            
            self.logger.info(f"Generated {len(suggestions)} preserve-ambient suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest preserve ambient: {e}")
            return []
    
    def suggest_leave_untouched(
        self,
        segments: List[SpeechSegment],
        audio_analyses: List[AudioAnalysis],
    ) -> List[EditSuggestion]:
        """Suggest sections that should be left untouched."""
        suggestions = []
        
        try:
            hooks = self.story_analyzer.identify_hooks(segments)
            discoveries = self.story_analyzer.identify_discoveries(segments)
            emotional = self.story_analyzer.identify_emotional_moments(segments)
            
            important_moments = hooks + discoveries + emotional
            
            for moment in important_moments:
                suggestion = EditSuggestion(
                    time_range=moment.time_range,
                    suggestion_type=EditSuggestionType.LEAVE_UNTOUCHED,
                    description=f"Important {moment.beat_type} moment - preserve as-is",
                    confidence=moment.importance,
                    reasoning="This moment is essential to story structure or emotional impact",
                    impact_level="high",
                )
                suggestions.append(suggestion)
            
            self.logger.info(f"Generated {len(suggestions)} leave-untouched suggestions")
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to suggest leave untouched: {e}")
            return []
    
    def generate_all_suggestions(
        self,
        segments: List[SpeechSegment],
        audio_analyses: List[AudioAnalysis],
    ) -> List[EditSuggestion]:
        """Generate all edit suggestions from available analysis."""
        try:
            all_suggestions = []
            
            all_suggestions.extend(self.suggest_leave_untouched(segments, audio_analyses))
            all_suggestions.extend(self.suggest_remove_silence(audio_analyses))
            all_suggestions.extend(self.suggest_preserve_silence(audio_analyses))
            all_suggestions.extend(self.suggest_remove_repetition(segments))
            all_suggestions.extend(self.suggest_improve_pacing(segments))
            all_suggestions.extend(self.suggest_preserve_ambient(audio_analyses))
            
            all_suggestions.sort(key=lambda s: s.time_range.start)
            
            self.logger.info(f"Generated {len(all_suggestions)} total suggestions")
            return all_suggestions
            
        except Exception as e:
            self.logger.error(f"Failed to generate suggestions: {e}")
            return []