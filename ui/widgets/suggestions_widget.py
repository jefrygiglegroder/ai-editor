from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QCheckBox,
    QSpinBox,
    QFrame,
    QHeaderView,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from loguru import logger


class SuggestionsWidget(QWidget):
    """Widget for displaying and filtering edit suggestions."""
    
    def __init__(self) -> None:
        """Initialize suggestions widget."""
        super().__init__()
        self.suggestions_data: list = []
        self._setup_ui()
    
    def _setup_ui(self) -> None:
        """Setup widget UI."""
        layout = QVBoxLayout()
        
        title = QLabel("Edit Suggestions")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        layout.addWidget(title)
        
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Filter by Type:"))
        self.type_filter = QComboBox()
        self.type_filter.addItems([
            "All",
            "Remove Silence",
            "Remove Repetition",
            "Preserve Silence",
            "Preserve Ambient",
            "Improve Pacing",
            "Leave Untouched",
        ])
        self.type_filter.currentTextChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self.type_filter)
        
        filter_layout.addSpacing(20)
        filter_layout.addWidget(QLabel("Minimum Confidence:"))
        self.confidence_filter = QSpinBox()
        self.confidence_filter.setMinimum(0)
        self.confidence_filter.setMaximum(100)
        self.confidence_filter.setValue(0)
        self.confidence_filter.setSuffix("%")
        self.confidence_filter.valueChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(self.confidence_filter)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        self.suggestions_table = QTableWidget()
        self.suggestions_table.setColumnCount(6)
        self.suggestions_table.setHorizontalHeaderLabels(
            ["Time", "Type", "Duration", "Confidence", "Impact", "Description"]
        )
        self.suggestions_table.setColumnWidth(0, 80)
        self.suggestions_table.setColumnWidth(1, 120)
        self.suggestions_table.setColumnWidth(2, 100)
        self.suggestions_table.setColumnWidth(3, 100)
        self.suggestions_table.setColumnWidth(4, 80)
        self.suggestions_table.setColumnWidth(5, 400)
        
        header = self.suggestions_table.horizontalHeader()
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        
        layout.addWidget(QLabel("Suggestions:"))
        layout.addWidget(self.suggestions_table)
        
        details_layout = QHBoxLayout()
        details_layout.addWidget(QLabel("Reasoning:"))
        self.reasoning_label = QLabel()
        self.reasoning_label.setWordWrap(True)
        details_layout.addWidget(self.reasoning_label)
        layout.addLayout(details_layout)
        
        button_layout = QHBoxLayout()
        
        self.accept_button = QPushButton("Accept Selected")
        self.accept_button.clicked.connect(self._on_accept_selected)
        button_layout.addWidget(self.accept_button)
        
        self.reject_button = QPushButton("Reject Selected")
        self.reject_button.clicked.connect(self._on_reject_selected)
        button_layout.addWidget(self.reject_button)
        
        self.accept_all_button = QPushButton("Accept All")
        self.accept_all_button.clicked.connect(self._on_accept_all)
        button_layout.addWidget(self.accept_all_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        self.suggestions_table.cellClicked.connect(self._on_suggestion_selected)
    
    def display_suggestions(self, suggestions: list) -> None:
        """Display suggestions in table."""
        self.suggestions_data = suggestions
        self._populate_table(suggestions)
    
    def _populate_table(self, suggestions: list) -> None:
        """Populate suggestions table."""
        self.suggestions_table.setRowCount(len(suggestions))
        
        for row, suggestion in enumerate(suggestions):
            time_item = QTableWidgetItem(f"{suggestion.get('time', ''):.1f}s")
            type_item = QTableWidgetItem(suggestion.get('type', ''))
            duration_item = QTableWidgetItem(f"{suggestion.get('duration', 0):.1f}s")
            confidence_item = QTableWidgetItem(f"{suggestion.get('confidence', 0):.1%}")
            impact_item = QTableWidgetItem(suggestion.get('impact', ''))
            description_item = QTableWidgetItem(suggestion.get('description', ''))
            
            impact_level = suggestion.get('impact', '').lower()
            if impact_level == 'high':
                impact_item.setBackground(QColor(255, 200, 200))
            elif impact_level == 'medium':
                impact_item.setBackground(QColor(255, 255, 200))
            
            self.suggestions_table.setItem(row, 0, time_item)
            self.suggestions_table.setItem(row, 1, type_item)
            self.suggestions_table.setItem(row, 2, duration_item)
            self.suggestions_table.setItem(row, 3, confidence_item)
            self.suggestions_table.setItem(row, 4, impact_item)
            self.suggestions_table.setItem(row, 5, description_item)
    
    def _on_filter_changed(self) -> None:
        """Handle filter changes."""
        selected_type = self.type_filter.currentText()
        min_confidence = self.confidence_filter.value() / 100.0
        
        filtered = self.suggestions_data
        
        if selected_type != "All":
            filtered = [s for s in filtered if s.get('type') == selected_type]
        
        filtered = [s for s in filtered if s.get('confidence', 0) >= min_confidence]
        
        self._populate_table(filtered)
    
    def _on_suggestion_selected(self, row: int, column: int) -> None:
        """Handle suggestion selection."""
        if row < len(self.suggestions_data):
            suggestion = self.suggestions_data[row]
            reasoning = suggestion.get('reasoning', 'No reasoning available')
            self.reasoning_label.setText(reasoning)
    
    def _on_accept_selected(self) -> None:
        """Accept selected suggestions."""
        selected_rows = self.suggestions_table.selectionModel().selectedRows()
        logger.info(f"Accepted {len(selected_rows)} suggestions")
    
    def _on_reject_selected(self) -> None:
        """Reject selected suggestions."""
        selected_rows = self.suggestions_table.selectionModel().selectedRows()
        logger.info(f"Rejected {len(selected_rows)} suggestions")
    
    def _on_accept_all(self) -> None:
        """Accept all suggestions."""
        logger.info(f"Accepted all {len(self.suggestions_data)} suggestions")