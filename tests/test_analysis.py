"""Tests for analysis modules."""
import pytest
from core.types import SpeechSegment, TimeRange, AudioAnalysis
from analysis.story_analyzer import StoryAnalyzer
from analysis.pacing_analyzer import PacingAnalyzer


class TestStoryAnalyzer:
    """Tests for StoryAnalyzer."""
    
    def test_identify_hooks(self) -> None:
        """Test hook identification."""
        analyzer = StoryAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(0, 5),
                text="Imagine this situation",
                confidence=0.9,
            ),
            SpeechSegment(
                time_range=TimeRange(5, 10),
                text="And then something happened",
                confidence=0.9,
            ),
        ]
        
        hooks = analyzer.identify_hooks(segments)
        assert len(hooks) > 0
    
    def test_identify_obstacles(self) -> None:
        """Test obstacle identification."""
        analyzer = StoryAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(0, 5),
                text="We faced a big problem",
                confidence=0.9,
            ),
        ]
        
        obstacles = analyzer.identify_obstacles(segments)
        assert len(obstacles) > 0
    
    def test_identify_discoveries(self) -> None:
        """Test discovery identification."""
        analyzer = StoryAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(0, 5),
                text="We discovered something amazing",
                confidence=0.9,
            ),
        ]
        
        discoveries = analyzer.identify_discoveries(segments)
        assert len(discoveries) > 0
    
    def test_identify_repetitive_content(self) -> None:
        """Test repetition identification."""
        analyzer = StoryAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(0, 5),
                text="The key point is that we need to understand",
                confidence=0.9,
            ),
            SpeechSegment(
                time_range=TimeRange(100, 105),
                text="The key point is that we need to understand",
                confidence=0.9,
            ),
        ]
        
        repetitions = analyzer.identify_repetitive_content(segments)
        assert len(repetitions) > 0


class TestPacingAnalyzer:
    """Tests for PacingAnalyzer."""
    
    def test_identify_dead_air(self) -> None:
        """Test dead air identification."""
        analyzer = PacingAnalyzer()
        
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
        
        dead_air = analyzer.identify_dead_air(analyses, threshold_seconds=1.5)
        assert len(dead_air) > 0
    
    def test_identify_slow_sections(self) -> None:
        """Test slow section identification."""
        analyzer = PacingAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(float(i), float(i+1)),
                text="word " * 2,
                confidence=0.9,
            )
            for i in range(10)
        ]
        
        slow_sections = analyzer.identify_slow_sections(segments, window_size=5, threshold_wps=1.0)
        assert isinstance(slow_sections, list)
    
    def test_calculate_pacing_consistency(self) -> None:
        """Test pacing consistency calculation."""
        analyzer = PacingAnalyzer()
        
        segments = [
            SpeechSegment(
                time_range=TimeRange(float(i), float(i+1)),
                text="word " * 5,
                confidence=0.9,
            )
            for i in range(10)
        ]
        
        consistency = analyzer.calculate_pacing_consistency(segments)
        assert 0.0 <= consistency <= 1.0