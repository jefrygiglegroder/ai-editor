from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass
from datetime import datetime
from loguru import logger
from core.types import (
    EditSuggestion,
    EditSuggestionType,
    VideoMetadata,
    TimeRange,
    Timestamp,
)
from core.exceptions import ExportError


@dataclass
class EditReport:
    """Summary report of edit suggestions."""
    video_file: str
    duration: str
    total_suggestions: int
    suggestions_by_type: dict
    total_cut_duration: float
    estimated_final_duration: float
    suggestions: List[EditSuggestion]
    generated_at: str


class ReportGenerator:
    """Generates comprehensive reports from analysis results."""
    
    def __init__(self) -> None:
        """Initialize report generator."""
        self.logger = logger
    
    def generate_report(
        self,
        video_metadata: VideoMetadata,
        suggestions: List[EditSuggestion],
    ) -> EditReport:
        """Generate comprehensive edit report."""
        try:
            suggestions_by_type = self._count_suggestions_by_type(suggestions)
            total_cut_duration = self._calculate_cut_duration(suggestions)
            estimated_final_duration = video_metadata.duration_seconds - total_cut_duration
            
            duration_ts = Timestamp.from_seconds(video_metadata.duration_seconds)
            
            report = EditReport(
                video_file=str(video_metadata.file_path),
                duration=str(duration_ts),
                total_suggestions=len(suggestions),
                suggestions_by_type=suggestions_by_type,
                total_cut_duration=total_cut_duration,
                estimated_final_duration=estimated_final_duration,
                suggestions=suggestions,
                generated_at=datetime.now().isoformat(),
            )
            
            self.logger.info(f"Generated report with {len(suggestions)} suggestions")
            return report
            
        except Exception as e:
            self.logger.error(f"Failed to generate report: {e}")
            raise ExportError(f"Failed to generate report: {e}")
    
    def export_report_to_text(
        self,
        report: EditReport,
        output_path: Path,
    ) -> Path:
        """Export report as human-readable text."""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                f.write("=" * 80 + "\n")
                f.write("AIEDITOR ANALYSIS REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                f.write("VIDEO INFORMATION\n")
                f.write("-" * 80 + "\n")
                f.write(f"File: {report.video_file}\n")
                f.write(f"Duration: {report.duration}\n")
                f.write(f"Estimated Final Duration: {Timestamp.from_seconds(report.estimated_final_duration)}\n")
                f.write(f"Potential Cuts: {report.total_cut_duration:.1f} seconds\n\n")
                
                f.write("SUGGESTION SUMMARY\n")
                f.write("-" * 80 + "\n")
                f.write(f"Total Suggestions: {report.total_suggestions}\n\n")
                
                for suggestion_type, count in sorted(report.suggestions_by_type.items()):
                    f.write(f"  {suggestion_type}: {count}\n")
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("DETAILED SUGGESTIONS\n")
                f.write("=" * 80 + "\n\n")
                
                for suggestion in report.suggestions:
                    start_ts = Timestamp.from_seconds(suggestion.time_range.start)
                    duration_ts = Timestamp.from_seconds(suggestion.time_range.duration)
                    
                    f.write(f"[{start_ts}]\n")
                    f.write(f"Type: {suggestion.suggestion_type.value}\n")
                    f.write(f"Duration: {duration_ts}\n")
                    f.write(f"Confidence: {suggestion.confidence:.1%}\n")
                    f.write(f"Impact: {suggestion.impact_level}\n")
                    f.write(f"Description: {suggestion.description}\n")
                    f.write(f"Reasoning: {suggestion.reasoning}\n")
                    f.write("\n")
                
                f.write("=" * 80 + "\n")
                f.write(f"Report Generated: {report.generated_at}\n")
            
            self.logger.info(f"Exported text report to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to export text report: {e}")
            raise ExportError(f"Failed to export report: {e}")
    
    def export_report_to_markdown(
        self,
        report: EditReport,
        output_path: Path,
    ) -> Path:
        """Export report as Markdown."""
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                f.write("# AIEditor Analysis Report\n\n")
                
                f.write("## Video Information\n\n")
                f.write(f"- **File**: `{report.video_file}`\n")
                f.write(f"- **Duration**: {report.duration}\n")
                f.write(f"- **Estimated Final Duration**: {Timestamp.from_seconds(report.estimated_final_duration)}\n")
                f.write(f"- **Potential Cuts**: {report.total_cut_duration:.1f} seconds\n\n")
                
                f.write("## Suggestion Summary\n\n")
                f.write(f"**Total Suggestions**: {report.total_suggestions}\n\n")
                
                f.write("| Type | Count |\n")
                f.write("|------|-------|\n")
                for suggestion_type, count in sorted(report.suggestions_by_type.items()):
                    f.write(f"| {suggestion_type} | {count} |\n")
                f.write("\n")
                
                f.write("## Detailed Suggestions\n\n")
                
                for suggestion in report.suggestions:
                    start_ts = Timestamp.from_seconds(suggestion.time_range.start)
                    duration_ts = Timestamp.from_seconds(suggestion.time_range.duration)
                    
                    f.write(f"### [{start_ts}] {suggestion.suggestion_type.value}\n\n")
                    f.write(f"- **Duration**: {duration_ts}\n")
                    f.write(f"- **Confidence**: {suggestion.confidence:.1%}\n")
                    f.write(f"- **Impact**: {suggestion.impact_level}\n")
                    f.write(f"- **Description**: {suggestion.description}\n")
                    f.write(f"- **Reasoning**: {suggestion.reasoning}\n\n")
                
                f.write(f"---\n\n")
                f.write(f"*Report Generated: {report.generated_at}*\n")
            
            self.logger.info(f"Exported markdown report to {output_path}")
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to export markdown report: {e}")
            raise ExportError(f"Failed to export report: {e}")
    
    @staticmethod
    def _count_suggestions_by_type(suggestions: List[EditSuggestion]) -> dict:
        """Count suggestions grouped by type."""
        counts = {}
        for suggestion in suggestions:
            suggestion_type = suggestion.suggestion_type.value
            counts[suggestion_type] = counts.get(suggestion_type, 0) + 1
        return counts
    
    @staticmethod
    def _calculate_cut_duration(suggestions: List[EditSuggestion]) -> float:
        """Calculate total duration of suggested cuts."""
        total = 0.0
        for suggestion in suggestions:
            if suggestion.suggestion_type in [
                EditSuggestionType.REMOVE_SILENCE,
                EditSuggestionType.REMOVE_REPETITION,
            ]:
                total += suggestion.time_range.duration
        return total