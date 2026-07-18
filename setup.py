#!/usr/bin/env python
"""Setup script for AIEditor."""
from setuptools import setup, find_packages
from pathlib import Path

project_dir = Path(__file__).parent
long_description = (project_dir / "README.md").read_text(encoding="utf-8")

setup(
    name="aieditor",
    version="1.0.0",
    description="AI-powered video analysis for intelligent edit suggestions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="AIEditor Contributors",
    author_email="info@aieditor.local",
    url="https://github.com/jefrygiglegroder/ai-editor",
    license="MIT",
    packages=find_packages(exclude=["tests", "tests.*"]),
    python_requires=">=3.12",
    install_requires=[
        "PySide6>=6.6.0",
        "loguru>=0.7.0",
        "pyyaml>=6.0",
        "sqlalchemy>=2.0",
        "librosa>=0.10.0",
        "numpy>=1.24.0",
        "opencv-python>=4.8.0",
        "faster-whisper>=1.0.0",
        "ultralytics>=8.0.0",
        "opentimelineio>=0.15.0",
        "soundfile>=0.12.1",
        "torch>=2.0.0",
        "torchvision>=0.15.0",
        "sentence-transformers>=2.2.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "isort>=5.12",
            "flake8>=6.0",
            "mypy>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "aieditor-cli=main:main",
            "aieditor=ui.app:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.12",
        "Topic :: Multimedia :: Video",
        "Topic :: Multimedia :: Sound/Audio",
    ],
    keywords="video analysis editing ai machine-learning documentary",
    project_urls={
        "Bug Reports": "https://github.com/jefrygiglegroder/ai-editor/issues",
        "Source": "https://github.com/jefrygiglegroder/ai-editor",
        "Documentation": "https://github.com/jefrygiglegroder/ai-editor/wiki",
    },
)