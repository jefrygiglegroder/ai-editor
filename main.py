"""AIEditor main application entry point."""
from pathlib import Path
import sys
from loguru import logger

from config.settings import Settings
from core.logging_config import LoggingConfig
from pipeline.processing_pipeline import ProcessingPipeline


def main() -> int:
    """Main application entry point."""
    try:
        config_path = Path("config.yaml")
        settings = Settings.load_from_file(config_path)
        settings.ensure_directories()
        
        log_file = settings.storage.temp_path / "aieditor.log"
        LoggingConfig.configure(
            log_level="INFO",
            log_file=log_file,
            verbose=settings.processing.verbose_logging,
        )
        
        logger.info("AIEditor started")
        logger.info(f"Configuration loaded from {config_path}")
        
        if len(sys.argv) < 2:
            logger.error("Usage: python main.py <video_file>")
            return 1
        
        video_path = Path(sys.argv[1])
        
        if not video_path.exists():
            logger.error(f"Video file not found: {video_path}")
            return 1
        
        pipeline = ProcessingPipeline(settings)
        video_id = pipeline.process_video(video_path)
        
        logger.info(f"Processing completed successfully")
        logger.info(f"Video ID: {video_id}")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        return 130
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())