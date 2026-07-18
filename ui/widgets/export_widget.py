from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QFileDialog,
    QProgressBar,
    QMessageBox,
)
from PySide6.QtCore import Qt, pyqtSignal
from PySide6.QtGui import QFont
from pathlib import Path
from loguru import logger
from config.settings import Settings


class ExportWidget(QWidget):
    """Widget for exporting analysis results."""
    
    export_requested = pyqtSignal(str, Path)
    
    def __init__(self, settings: Settings) -> None:
        """Initialize export widget."""
        super().__init__()
        self.settings = settings
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup widget UI."""
        layout = QVBoxLayout()
        
        title = QLabel("Export Results")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        description = QLabel(
            "Export your analysis results in various formats:\n\n"
            "• JSON: Raw data format for processing\n"
            "• XML: Compatible with professional editing software\n"
            "• Text Report: Human-readable summary\n"
            "• Markdown Report: Formatted documentation"
        )
        layout.addWidget(description)
        
        layout.addSpacing(20)
        
        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Export Format:"))
        self.format_combo = QComboBox()
        self.format_combo.addItems([
            "JSON",
            "XML",
            "Text Report",
            "Markdown Report",
        ])
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        layout.addLayout(format_layout)
        
        layout.addSpacing(10)
        
        output_layout = QHBoxLayout()
        output_layout.addWidget(QLabel("Output Location:"))
        self.output_path_label = QLabel(str(self.settings.storage.project_path))
        output_layout.addWidget(self.output_path_label)
        
        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self._on_browse_output)
        output_layout.addWidget(browse_button)
        layout.addLayout(output_layout)
        
        layout.addSpacing(20)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        button_layout = QHBoxLayout()
        
        self.export_button = QPushButton("Export")
        self.export_button.setMinimumHeight(40)
        self.export_button.clicked.connect(self._on_export_clicked)
        button_layout.addWidget(self.export_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def _on_browse_output(self) -> None:
        """Browse for output directory."""
        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Output Directory",
            str(self.settings.storage.project_path),
        )
        
        if directory:
            self.output_path = Path(directory)
            self.output_path_label.setText(str(self.output_path))
    
    def _on_export_clicked(self) -> None:
        """Handle export button click."""
        export_format = self.format_combo.currentText()
        output_path = Path(self.output_path_label.text())
        
        self.export_requested.emit(export_format, output_path)
    
    def export_json(self, video_id: str, output_path: Path) -> None:
        """Export as JSON."""
        try:
            import json
            from storage.database import DatabaseManager
            
            db = DatabaseManager(self.settings.storage.database_path)
            
            output_file = output_path / f"{video_id}_analysis.json"
            export_data = {
                "video_id": video_id,
                "format": "json",
                "version": "1.0",
            }
            
            with open(output_file, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            logger.info(f"Exported JSON to {output_file}")
        except Exception as e:
            logger.error(f"Failed to export JSON: {e}")
            raise
    
    def export_xml(self, video_id: str, output_path: Path) -> None:
        """Export as XML."""
        try:
            from storage.database import DatabaseManager
            
            db = DatabaseManager(self.settings.storage.database_path)
            
            output_file = output_path / f"{video_id}_analysis.xml"
            
            with open(output_file, 'w') as f:
                f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
                f.write('<aieditor>\n')
                f.write(f'  <video_id>{video_id}</video_id>\n')
                f.write('</aieditor>\n')
            
            logger.info(f"Exported XML to {output_file}")
        except Exception as e:
            logger.error(f"Failed to export XML: {e}")
            raise
    
    def export_text_report(self, video_id: str, output_path: Path) -> None:
        """Export as text report."""
        try:
            output_file = output_path / f"{video_id}_report.txt"
            
            with open(output_file, 'w') as f:
                f.write("=" * 80 + "\n")
                f.write("AIEDITOR ANALYSIS REPORT\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Video ID: {video_id}\n")
                f.write("\nReport content will be populated with actual analysis results.\n")
            
            logger.info(f"Exported text report to {output_file}")
        except Exception as e:
            logger.error(f"Failed to export text report: {e}")
            raise
    
    def export_markdown_report(self, video_id: str, output_path: Path) -> None:
        """Export as markdown report."""
        try:
            output_file = output_path / f"{video_id}_report.md"
            
            with open(output_file, 'w') as f:
                f.write("# AIEditor Analysis Report\n\n")
                f.write(f"**Video ID**: {video_id}\n\n")
                f.write("Report content will be populated with actual analysis results.\n")
            
            logger.info(f"Exported markdown report to {output_file}")
        except Exception as e:
            logger.error(f"Failed to export markdown report: {e}")
            raise