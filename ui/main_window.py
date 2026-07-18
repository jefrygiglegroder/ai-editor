from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QPushButton,
    QLabel,
    QProgressBar,
    QStatusBar,
    QMenuBar,
    QMenu,
    QFileDialog,
    QMessageBox,
)
from PySide6.QtCore import Qt, QThread, pyqtSignal
from PySide6.QtGui import QIcon, QFont
from pathlib import Path
from loguru import logger

from config.settings import Settings
from pipeline.processing_pipeline import ProcessingPipeline
from ui.widgets.video_import_widget import VideoImportWidget
from ui.widgets.analysis_widget import AnalysisWidget
from ui.widgets.suggestions_widget import SuggestionsWidget
from ui.widgets.export_widget import ExportWidget


class ProcessingThread(QThread):
    """Worker thread for video processing."""
    
    started = pyqtSignal()
    progress = pyqtSignal(int, str)
    completed = pyqtSignal(str)
    error = pyqtSignal(str)
    
    def __init__(self, pipeline: ProcessingPipeline, video_path: Path) -> None:
        """Initialize processing thread."""
        super().__init__()
        self.pipeline = pipeline
        self.video_path = video_path
    
    def run(self) -> None:
        """Run video processing in background thread."""
        try:
            self.started.emit()
            video_id = self.pipeline.process_video(self.video_path)
            self.completed.emit(video_id)
        except Exception as e:
            logger.error(f"Processing thread error: {e}")
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window for AIEditor."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize main window."""
        super().__init__()
        self.settings = settings
        self.pipeline = ProcessingPipeline(settings)
        self.current_video_id: str | None = None
        self.processing_thread: ProcessingThread | None = None
        
        self.setWindowTitle("AIEditor - AI-Powered Video Analysis")
        self.setGeometry(100, 100, 1400, 900)
        
        self._setup_ui()
        self._connect_signals()
    
    def _setup_ui(self) -> None:
        """Setup main UI layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        
        self.tabs = QTabWidget()
        self.video_import_widget = VideoImportWidget()
        self.analysis_widget = AnalysisWidget()
        self.suggestions_widget = SuggestionsWidget()
        self.export_widget = ExportWidget(self.settings)
        
        self.tabs.addTab(self.video_import_widget, "Import Video")
        self.tabs.addTab(self.analysis_widget, "Analysis")
        self.tabs.addTab(self.suggestions_widget, "Suggestions")
        self.tabs.addTab(self.export_widget, "Export")
        
        main_layout.addWidget(self.tabs)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)
        main_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Ready")
        main_layout.addWidget(self.status_label)
        
        central_widget.setLayout(main_layout)
        
        self._setup_menu_bar()
        self._setup_status_bar()
    
    def _setup_menu_bar(self) -> None:
        """Setup application menu bar."""
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("&File")
        
        import_action = file_menu.addAction("&Import Video")
        import_action.triggered.connect(self._on_import_video)
        
        file_menu.addSeparator()
        
        exit_action = file_menu.addAction("E&xit")
        exit_action.triggered.connect(self.close)
        
        help_menu = menubar.addMenu("&Help")
        
        about_action = help_menu.addAction("&About")
        about_action.triggered.connect(self._on_about)
    
    def _setup_status_bar(self) -> None:
        """Setup status bar."""
        self.statusBar().showMessage("Ready")
    
    def _connect_signals(self) -> None:
        """Connect UI signals to slots."""
        self.video_import_widget.video_selected.connect(self._on_video_selected)
        self.export_widget.export_requested.connect(self._on_export_requested)
    
    def _on_import_video(self) -> None:
        """Handle import video from menu."""
        self.tabs.setCurrentWidget(self.video_import_widget)
        self.video_import_widget.open_file_dialog()
    
    def _on_video_selected(self, video_path: Path) -> None:
        """Handle video selection."""
        try:
            self.status_label.setText(f"Processing: {video_path.name}")
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.tabs.setEnabled(False)
            
            self.processing_thread = ProcessingThread(self.pipeline, video_path)
            self.processing_thread.progress.connect(self._on_progress)
            self.processing_thread.completed.connect(self._on_processing_completed)
            self.processing_thread.error.connect(self._on_processing_error)
            self.processing_thread.start()
            
        except Exception as e:
            logger.error(f"Error importing video: {e}")
            QMessageBox.critical(self, "Error", f"Failed to import video: {e}")
    
    def _on_progress(self, value: int, message: str) -> None:
        """Handle processing progress update."""
        self.progress_bar.setValue(value)
        self.status_label.setText(message)
    
    def _on_processing_completed(self, video_id: str) -> None:
        """Handle processing completion."""
        self.current_video_id = video_id
        self.progress_bar.setVisible(False)
        self.tabs.setEnabled(True)
        self.status_label.setText(f"Processing completed. Video ID: {video_id}")
        
        QMessageBox.information(
            self,
            "Processing Complete",
            f"Video analysis completed successfully.\n\nVideo ID: {video_id}",
        )
        
        self.tabs.setCurrentWidget(self.suggestions_widget)
    
    def _on_processing_error(self, error_message: str) -> None:
        """Handle processing error."""
        self.progress_bar.setVisible(False)
        self.tabs.setEnabled(True)
        self.status_label.setText("Error during processing")
        logger.error(f"Processing error: {error_message}")
        
        QMessageBox.critical(
            self,
            "Processing Error",
            f"An error occurred during processing:\n\n{error_message}",
        )
    
    def _on_export_requested(self, export_format: str, output_path: Path) -> None:
        """Handle export request."""
        if not self.current_video_id:
            QMessageBox.warning(
                self,
                "No Video",
                "Please process a video first before exporting.",
            )
            return
        
        try:
            self.status_label.setText(f"Exporting as {export_format}...")
            
            if export_format == "JSON":
                self.export_widget.export_json(self.current_video_id, output_path)
            elif export_format == "XML":
                self.export_widget.export_xml(self.current_video_id, output_path)
            elif export_format == "Text Report":
                self.export_widget.export_text_report(self.current_video_id, output_path)
            elif export_format == "Markdown Report":
                self.export_widget.export_markdown_report(self.current_video_id, output_path)
            
            self.status_label.setText(f"Export completed: {output_path}")
            QMessageBox.information(
                self,
                "Export Complete",
                f"Data exported successfully to:\n{output_path}",
            )
        except Exception as e:
            logger.error(f"Export error: {e}")
            QMessageBox.critical(self, "Export Error", f"Failed to export: {e}")
    
    def _on_about(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About AIEditor",
            "AIEditor v1.0\n\n"
            "An AI-powered video analysis application for intelligent edit suggestions.\n\n"
            "Analyzes videos to understand storytelling and suggest invisible edits "
            "following professional documentary editing principles.\n\n"
            "© 2026 - Open Source Project",
        )