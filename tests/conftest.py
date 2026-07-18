"""Test configuration and fixtures."""
import pytest
from pathlib import Path
from config.settings import Settings
from storage.database import DatabaseManager
from pipeline.processing_pipeline import ProcessingPipeline


@pytest.fixture
def test_settings() -> Settings:
    """Provide test settings."""
    settings = Settings()
    settings.storage.database_path = Path("tests/data/test.db")
    settings.storage.temp_path = Path("tests/data/temp")
    settings.storage.cache_path = Path("tests/data/cache")
    return settings


@pytest.fixture
def test_database(test_settings: Settings) -> DatabaseManager:
    """Provide test database."""
    test_settings.storage.database_path.parent.mkdir(parents=True, exist_ok=True)
    db = DatabaseManager(test_settings.storage.database_path)
    yield db
    
    if test_settings.storage.database_path.exists():
        test_settings.storage.database_path.unlink()


@pytest.fixture
def test_pipeline(test_settings: Settings) -> ProcessingPipeline:
    """Provide test processing pipeline."""
    return ProcessingPipeline(test_settings)


@pytest.fixture
def test_data_dir() -> Path:
    """Provide test data directory."""
    test_dir = Path("tests/data")
    test_dir.mkdir(parents=True, exist_ok=True)
    return test_dir