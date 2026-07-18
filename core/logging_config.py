import sys
from pathlib import Path
from loguru import logger
from typing import Optional


class LoggingConfig:
    """Configure application logging with loguru."""
    
    _configured: bool = False
    
    @classmethod
    def configure(
        cls,
        log_level: str = "INFO",
        log_file: Optional[Path] = None,
        verbose: bool = False,
    ) -> None:
        """Configure logging for the application."""
        if cls._configured:
            return
        
        logger.remove()
        
        log_level = "DEBUG" if verbose else log_level
        
        logger.add(
            sys.stderr,
            format="<level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            level=log_level,
            colorize=True,
        )
        
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            logger.add(
                log_file,
                format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
                level=log_level,
                rotation="500 MB",
                retention="7 days",
            )
        
        cls._configured = True
        logger.info(f"Logging configured at level: {log_level}")