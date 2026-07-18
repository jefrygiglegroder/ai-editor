"""Tests for export modules."""
import pytest
from pathlib import Path
from core.types import EditSuggestion, EditSuggestionType, TimeRange, VideoMetadata
from export.report_generator import ReportGenerator


def test_report_generation() -> None:
    """Test report generation."""
    generator = ReportGenerator()
    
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
    
    suggestions = [
        EditSuggestion(
            time_range=TimeRange(10, 15),
            suggestion_type=EditSuggestionType.REMOVE_SILENCE,
            description="Remove silence",
            confidence=0.9,
            reasoning="Dead air",
            impact_level="medium",
        ),
    ]
    
    report = generator.generate_report(metadata, suggestions)
    
    assert report.total_suggestions == 1
    assert report.video_file == "test.mp4"
    assert len(report.suggestions_by_type) > 0


def test_report_export_text(tmp_path: Path) -> None:
    """Test text report export."""
    generator = ReportGenerator()
    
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
    
    suggestions = [
        EditSuggestion(
            time_range=TimeRange(10, 15),
            suggestion_type=EditSuggestionType.REMOVE_SILENCE,
            description="Remove silence",
            confidence=0.9,
            reasoning="Dead air",
            impact_level="medium",
        ),
    ]
    
    report = generator.generate_report(metadata, suggestions)
    output_file = tmp_path / "report.txt"
    
    result = generator.export_report_to_text(report, output_file)
    
    assert result.exists()
    assert result.read_text().find("AIEDITOR ANALYSIS REPORT") >= 0


def test_report_export_markdown(tmp_path: Path) -> None:
    """Test markdown report export."""
    generator = ReportGenerator()
    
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
    
    suggestions = [
        EditSuggestion(
            time_range=TimeRange(10, 15),
            suggestion_type=EditSuggestionType.REMOVE_SILENCE,
            description="Remove silence",
            confidence=0.9,
            reasoning="Dead air",
            impact_level="medium",
        ),
    ]
    
    report = generator.generate_report(metadata, suggestions)
    output_file = tmp_path / "report.md"
    
    result = generator.export_report_to_markdown(report, output_file)
    
    assert result.exists()
    assert result.read_text().find("AIEditor Analysis Report") >= 0