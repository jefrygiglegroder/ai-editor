from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QFileDialog,
    QFrame,
)
from PySide6.QtCore import Qt, pyqtSignal
from PySide6.QtGui import QIcon, QFont, QColor, QPixmap
from pathlib import Path
from loguru import logger


class VideoImportWidget(QWidget):
    """Widget for video import functionality."""
    
    video_selected = pyqtSignal(Path)
    
    def __init__(self) -> None:
        """Initialize video import widget."""
        super().__init__()
        self.selected_video_path: Path | None = None
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup widget UI."""
        layout = QVBoxLayout()
        
        title = QLabel("Import Video for Analysis")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        description = QLabel(
            "Select a video file to analyze.\n\n"
            "Supported formats: MP4, MOV, AVI, MKV, WebM\n"
            "Maximum duration: 15 hours\n\n"
            "The analysis will:\n"
            "• Transcribe speech\n"
            "• Detect scenes and motion\n"
            "• Analyze pacing and storytelling\n"
            "• Suggest invisible edits"
        )
        layout.addWidget(description)
        
        layout.addSpacing(20)
        
        self.video_info_frame = QFrame()
        self.video_info_frame.setStyleSheet("QFrame { border: 1px solid #cccccc; padding: 10px; }")
        self.video_info_frame.setVisible(False)
        info_layout = QVBoxLayout()
        
        self.video_name_label = QLabel()
        info_layout.addWidget(QLabel("Selected Video:"))
        info_layout.addWidget(self.video_name_label)
        
        self.video_path_label = QLabel()
        self.video_path_label.setWordWrap(True)
        info_layout.addWidget(self.video_path_label)
        
        self.video_info_frame.setLayout(info_layout)
        layout.addWidget(self.video_info_frame)
        
        layout.addSpacing(20)
        
        button_layout = QHBoxLayout()
        
        self.import_button = QPushButton("Select Video File")
        self.import_button.setMinimumHeight(50)
        self.import_button.clicked.connect(self.open_file_dialog)
        button_layout.addWidget(self.import_button)
        
        self.analyze_button = QPushButton("Start Analysis")
        self.analyze_button.setMinimumHeight(50)
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self._on_analyze_clicked)
        button_layout.addWidget(self.analyze_button)
        
        layout.addLayout(button_layout)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def open_file_dialog(self) -> None:
        """Open file dialog to select video."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video File",
            "",
            "Video Files (*.mp4 *.mov *.avi *.mkv *.webm);;All Files (*)",
        )
        
        if file_path:
            self.selected_video_path = Path(file_path)
            self._update_video_info()
    
    def _update_video_info(self) -> None:
        """Update UI with selected video information."""
        if not self.selected_video_path:
            return
        
        self.video_name_label.setText(self.selected_video_path.name)
        self.video_path_label.setText(str(self.selected_video_path))
        
        file_size_mb = self.selected_video_path.stat().st_size / (1024 * 1024)
        size_text = f"File Size: {file_size_mb:.1f} MB"
        
        self.video_info_frame.setVisible(True)
        self.analyze_button.setEnabled(True)
        
        logger.info(f"Video selected: {self.selected_video_path}")
    
    def _on_analyze_clicked(self) -> None:
        """Handle analyze button click."""
        if self.selected_video_path:
            self.video_selected.emit(self.selected_video_path)