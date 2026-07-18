# AIEditor

AI-powered video analysis tool for intelligent edit suggestions following invisible editing principles.

## Overview

AIEditor is a local, open-source application that analyzes extremely long video recordings (up to 15 hours) to understand storytelling and suggest invisible editing decisions like an experienced documentary editor.

**Goal**: NOT automatic editing, but intelligent analysis and suggestions.

## Features

- **Video Analysis**: Comprehensive analysis of video content
  - Scene detection and motion analysis
  - Speech transcription with emotion detection
  - Speaker identification and role detection
  - Object detection using YOLO

- **Intelligent Suggestions**: Following invisible editing principles
  - Remove unnecessary silence
  - Remove repeated explanations
  - Preserve meaningful pauses
  - Improve pacing
  - Maintain natural ambience
  - Identify emotional moments

- **Story Analysis**
  - Narrative structure detection
  - Hook identification
  - Obstacle and discovery moments
  - Emotional arc analysis
  - Pacing consistency evaluation

- **Export Options**
  - JSON: Raw data format
  - XML: Professional video editor compatibility
  - Text/Markdown reports: Human-readable summaries
  - OpenTimelineIO format

- **Long Video Support**
  - Handles videos up to 15 hours
  - Streaming and chunk processing
  - Resume capability
  - Database storage of intermediate results

## Tech Stack

- **Language**: Python 3.12
- **Desktop UI**: PySide6
- **Video Processing**: FFmpeg, OpenCV
- **Speech**: Faster-Whisper
- **Vision**: YOLO, CLIP, Sentence Transformers
- **Audio**: Librosa, PyDub
- **Storage**: SQLite
- **Timeline**: OpenTimelineIO

## Installation

### Requirements
- Python 3.12+
- FFmpeg (for video processing)
- CUDA-capable GPU (optional, for faster processing)

### From Source

```bash
git clone https://github.com/jefrygiglegroder/ai-editor.git
cd ai-editor

# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

## Usage

### GUI Application

```bash
aieditor
```

The GUI provides:
- Video import interface
- Real-time analysis progress
- Interactive suggestions review
- Multiple export options

### Command Line

```bash
aieditor-cli <video_file>
```

## Architecture

```
Video Import
    ↓
Chunk Processing
    ↓
Frame Extraction
    ↓
Audio Extraction
    ↓
Scene Detection
    ↓
Speech Transcription
    ↓
Speaker Detection
    ↓
Object Detection
    ↓
Motion Analysis
    ↓
Audio Analysis
    ↓
Ambient Sound Detection
    ↓
Story Analysis
    ↓
Emotion Analysis
    ↓
Pacing Analysis
    ↓
Edit Suggestion Engine
    ↓
Timeline Generation
    ↓
Export
```

## Project Structure

```
aieditor/
├── config/              # Configuration settings
├── core/                # Core data types and exceptions
├── storage/             # Database management
├── processing/          # Video, audio, vision processing
├── analysis/            # Story and pacing analysis
├── suggestions/         # Edit suggestion engine
├── export/              # Export functionality
├── pipeline/            # Main processing pipeline
├── ui/                  # PySide6 GUI
├── tests/               # Test suite
├── main.py              # CLI entry point
└── README.md            # This file
```

## Configuration

Edit `config.yaml` to customize:

```yaml
video:
  max_chunk_duration_seconds: 300
  frame_extraction_interval: 30
  target_fps: 24

audio:
  sample_rate: 16000
  mono: true

processing:
  max_workers: 4
  enable_gpu: true
  cache_intermediate_results: true

models:
  whisper_model_size: base
  yolo_model_size: m
  device: cuda
```

## Development

### Running Tests

```bash
pytest
pytest --cov  # With coverage
pytest -v     # Verbose
```

### Code Quality

```bash
# Format code
black .
isort .

# Lint
flake8 .

# Type checking
mypy .
```

## Editing Philosophy

AIEditor follows invisible editing principles:

1. **Move the story forward**: Only suggest cuts that serve narrative
2. **Improve understanding**: Remove confusion and repetition
3. **Increase emotional impact**: Preserve and enhance key moments
4. **Improve pacing**: Tighten where needed, preserve meaningful pauses
5. **Remove unnecessary content**: Only silence and true redundancy

### What NOT to do
- Over-editing
- Meme editing
- Random effects
- Excessive cuts
- Visual noise

## API Documentation

### VideoProcessor

```python
from processing.video_processor import VideoProcessor

processor = VideoProcessor(settings)
metadata = processor.get_video_metadata(video_path)
frames = processor.extract_frames(video_path, output_dir)
audio = processor.extract_audio(video_path, audio_path)
```

### SpeechProcessor

```python
from processing.speech_processor import SpeechProcessor

processor = SpeechProcessor(settings)
segments = processor.transcribe_audio(audio_path)
labeled = processor.detect_speaker_changes(segments)
emotional = processor.detect_emotions(labeled)
```

### SuggestionEngine

```python
from suggestions.suggestion_engine import SuggestionEngine

engine = SuggestionEngine()
suggestions = engine.generate_all_suggestions(speech_segments, audio_analyses)
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run tests and linting
6. Submit a pull request

## Performance Considerations

- **Long videos**: Uses chunking and streaming to handle 15+ hour videos
- **GPU acceleration**: Supports CUDA for faster processing
- **Database caching**: Stores intermediate results for resume capability
- **Configurable processing**: Adjust workers and settings for your hardware

## Known Limitations

- Requires significant GPU memory for large models
- Processing time varies with video length (15-hour video may take several hours)
- Some models require download on first use (1-2GB total)
- Best results with clear audio and dialogue-heavy content

## Future Enhancements

- [ ] Multi-language support
- [ ] Real-time preview playback
- [ ] Manual edit timeline adjustment
- [ ] Plugin system for custom analysis
- [ ] Batch processing multiple videos
- [ ] Cloud processing option
- [ ] Advanced color grading suggestions
- [ ] Background music analysis

## License

MIT License - See LICENSE file for details

## Support

- **Issues**: Report bugs on GitHub Issues
- **Discussions**: Ask questions on GitHub Discussions
- **Documentation**: Check the Wiki for guides and tutorials

## Acknowledgments

Built with:
- OpenAI Whisper (speech recognition)
- Ultralytics YOLO (object detection)
- FFmpeg (video processing)
- OpenTimelineIO (timeline format)
- And many other open-source projects

## Contact

For questions or feedback, please open an issue on GitHub.

---

**AIEditor**: Making professional documentary editing accessible to everyone.
