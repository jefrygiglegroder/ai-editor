from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QFrame,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from loguru import logger


class AnalysisWidget(QWidget):
    """Widget for displaying analysis results."""
    
    def __init__(self) -> None:
        """Initialize analysis widget."""
        super().__init__()
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup widget UI."""
        layout = QVBoxLayout()
        
        title = QLabel("Analysis Results")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        self.tabs = QTabWidget()
        
        self.summary_tab = self._create_summary_tab()
        self.speech_tab = self._create_speech_tab()
        self.audio_tab = self._create_audio_tab()
        self.story_tab = self._create_story_tab()
        
        self.tabs.addTab(self.summary_tab, "Summary")
        self.tabs.addTab(self.speech_tab, "Speech")
        self.tabs.addTab(self.audio_tab, "Audio")
        self.tabs.addTab(self.story_tab, "Story")
        
        layout.addWidget(self.tabs)
        self.setLayout(layout)
    
    def _create_summary_tab(self) -> QWidget:
        """Create summary tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Video Analysis Summary"))
        
        self.summary_text = QTextEdit()
        self.summary_text.setReadOnly(True)
        self.summary_text.setPlaceholderText(
            "Analysis summary will appear here after processing completes."
        )
        layout.addWidget(self.summary_text)
        
        widget.setLayout(layout)
        return widget
    
    def _create_speech_tab(self) -> QWidget:
        """Create speech analysis tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Speech Segments"))
        
        self.speech_table = QTableWidget()
        self.speech_table.setColumnCount(5)
        self.speech_table.setHorizontalHeaderLabels(
            ["Time", "Speaker", "Text", "Emotion", "Confidence"]
        )
        self.speech_table.setColumnWidth(0, 80)
        self.speech_table.setColumnWidth(1, 80)
        self.speech_table.setColumnWidth(2, 400)
        self.speech_table.setColumnWidth(3, 100)
        self.speech_table.setColumnWidth(4, 100)
        layout.addWidget(self.speech_table)
        
        widget.setLayout(layout)
        return widget
    
    def _create_audio_tab(self) -> QWidget:
        """Create audio analysis tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Audio Analysis"))
        
        self.audio_table = QTableWidget()
        self.audio_table.setColumnCount(6)
        self.audio_table.setHorizontalHeaderLabels(
            ["Time", "Type", "Energy", "Silent", "Ambient", "Duration"]
        )
        self.audio_table.setColumnWidth(0, 80)
        self.audio_table.setColumnWidth(1, 100)
        self.audio_table.setColumnWidth(2, 80)
        self.audio_table.setColumnWidth(3, 70)
        self.audio_table.setColumnWidth(4, 80)
        self.audio_table.setColumnWidth(5, 100)
        layout.addWidget(self.audio_table)
        
        widget.setLayout(layout)
        return widget
    
    def _create_story_tab(self) -> QWidget:
        """Create story analysis tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Story Structure"))
        
        self.story_text = QTextEdit()
        self.story_text.setReadOnly(True)
        self.story_text.setPlaceholderText(
            "Story analysis including hooks, obstacles, discoveries, and emotional moments."
        )
        layout.addWidget(self.story_text)
        
        widget.setLayout(layout)
        return widget
    
    def display_analysis_results(self, analysis_data: dict) -> None:
        """Display analysis results in the widget."""
        try:
            if "summary" in analysis_data:
                self.summary_text.setText(analysis_data["summary"])
            
            if "speech_segments" in analysis_data:
                self._populate_speech_table(analysis_data["speech_segments"])
            
            if "audio_analysis" in analysis_data:
                self._populate_audio_table(analysis_data["audio_analysis"])
            
            if "story_analysis" in analysis_data:
                self.story_text.setText(analysis_data["story_analysis"])
        except Exception as e:
            logger.error(f"Failed to display analysis results: {e}")
    
    def _populate_speech_table(self, segments: list) -> None:
        """Populate speech segments table."""
        self.speech_table.setRowCount(len(segments))
        
        for row, segment in enumerate(segments):
            time_item = QTableWidgetItem(f"{segment.get('time', ''):.1f}s")
            speaker_item = QTableWidgetItem(segment.get('speaker', 'Unknown'))
            text_item = QTableWidgetItem(segment.get('text', '')[:50] + "...")
            emotion_item = QTableWidgetItem(segment.get('emotion', 'Neutral'))
            confidence_item = QTableWidgetItem(f"{segment.get('confidence', 0):.1%}")
            
            self.speech_table.setItem(row, 0, time_item)
            self.speech_table.setItem(row, 1, speaker_item)
            self.speech_table.setItem(row, 2, text_item)
            self.speech_table.setItem(row, 3, emotion_item)
            self.speech_table.setItem(row, 4, confidence_item)
    
    def _populate_audio_table(self, analyses: list) -> None:
        """Populate audio analysis table."""
        self.audio_table.setRowCount(len(analyses))
        
        for row, analysis in enumerate(analyses):
            time_item = QTableWidgetItem(f"{analysis.get('time', ''):.1f}s")
            type_item = QTableWidgetItem(analysis.get('type', 'Unknown'))
            energy_item = QTableWidgetItem(f"{analysis.get('energy', 0):.2f}")
            silent_item = QTableWidgetItem("Yes" if analysis.get('silent', False) else "No")
            ambient_item = QTableWidgetItem("Yes" if analysis.get('ambient', False) else "No")
            duration_item = QTableWidgetItem(f"{analysis.get('duration', 0):.2f}s")
            
            self.audio_table.setItem(row, 0, time_item)
            self.audio_table.setItem(row, 1, type_item)
            self.audio_table.setItem(row, 2, energy_item)
            self.audio_table.setItem(row, 3, silent_item)
            self.audio_table.setItem(row, 4, ambient_item)
            self.audio_table.setItem(row, 5, duration_item)