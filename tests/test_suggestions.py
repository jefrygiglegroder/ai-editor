"""Tests for suggestion engine."""
import pytest
from core.types import SpeechSegment, AudioAnalysis, TimeRange
from suggestions.suggestion_engine import SuggestionEngine


class TestSuggestionEngine:
    """Tests for SuggestionEngine."""
    
    def test_suggest_remove_silence(self) -> None:
        """Test remove silence suggestion."""
        engine = SuggestionEngine()
        
        analyses = [
            AudioAnalysis(
                time_range=TimeRange(0, 1),
                is_silent=False,
            ),
            AudioAnalysis(
                time_range=TimeRange(1, 2),
                is_silent=True,
            ),
            AudioAnalysis(
                time_range=TimeRange(2, 3),
                is_silent=True,
            ),
            AudioAnalysis(
                time_range=TimeRange(3, 4),
                is_silent=True,
            ),
            AudioAnalysis(
                time_range=TimeRange(4, 5),
                is_silent=False,
            ),
        ]
        
        suggestions = engine.suggest_remove_silence(analyses)
        assert len(suggestions) > 0
    
    def test_suggest_preserve_silence(self) -> None:
        """Test preserve silence suggestion."""
        engine = SuggestionEngine()
        
        analyses = [
            AudioAnalysis(
                time_range=TimeRange(0, 0.5),
                is_silent=False,
            ),
            AudioAnalysis(
                time_range=TimeRange(0.5, 1.0),
                is_silent=True,
            ),
            AudioAnalysis(
                time_range=TimeRange(1.0, 1.5),
                is_silent=False,
            ),
        ]
        
        suggestions = engine.suggest_preserve_silence(analyses)
        assert len(suggestions) > 0
    
    def test_suggest_preserve_ambient(self) -> None:
        """Test preserve ambient suggestion."""
        engine = SuggestionEngine()
        
        analyses = [
            AudioAnalysis(
                time_range=TimeRange(0, 1),
                is_silent=False,
                is_ambient=True,
                sound_type="ambient",
            ),
        ]
        
        suggestions = engine.suggest_preserve_ambient(analyses)
        assert len(suggestions) > 0
    
    def test_generate_all_suggestions(self) -> None:
        """Test all suggestions generation."""
        engine = SuggestionEngine()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(0, 5),
                text="This is important content",
                confidence=0.9,
            ),
        ]
        
        analyses = [
            AudioAnalysis(
                time_range=TimeRange(0, 5),
                is_silent=False,
                is_ambient=False,
            ),
        ]
        
        suggestions = engine.generate_all_suggestions(segments, analyses)
        assert len(suggestions) > 0