"""Application entry point for AIEditor GUI."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from loguru import logger

from config.settings import Settings
from core.logging_config import LoggingConfig
from ui.main_window import MainWindow


def main() -> int:
    """Main application entry point for GUI."""
    try:
        config_path = Path("config.yaml")
        settings = Settings.load_from_file(config_path)
        settings.ensure_directories()
        
        log_file = settings.storage.temp_path / "aieditor_gui.log"
        LoggingConfig.configure(
            log_level="INFO",
            log_file=log_file,
            verbose=settings.processing.verbose_logging,
        )
        
        logger.info("Starting AIEditor GUI")
        
        app = QApplication(sys.argv)
        app.setApplicationName("AIEditor")
        app.setApplicationVersion("1.0")
        
        window = MainWindow(settings)
        window.show()
        
        logger.info("GUI window displayed")
        return app.exec()
        
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())