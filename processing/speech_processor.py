from pathlib import Path
from typing import List, Optional, Generator
import numpy as np
from faster_whisper import WhisperModel
from loguru import logger
from core.types import SpeechSegment, TimeRange, SpeakerRole
from core.exceptions import SpeechRecognitionError
from config.settings import Settings


class SpeechProcessor:
    """Handles speech recognition and speaker detection."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize speech processor."""
        self.settings = settings
        self.model_settings = settings.models
        
        try:
            model_size = self.model_settings.whisper_model_size
            device = self.model_settings.device
            logger.info(f"Loading Whisper model: {model_size}")
            self.model = WhisperModel(
                model_size,
                device=device,
                compute_type="float32" if device == "cpu" else "float16",
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise SpeechRecognitionError(f"Failed to load model: {e}")
    
    def transcribe_audio(
        self,
        audio_path: Path,
        language: Optional[str] = None,
    ) -> Generator[SpeechSegment, None, None]:
        """Transcribe audio file and yield speech segments."""
        if not audio_path.exists():
            raise SpeechRecognitionError(f"Audio file not found: {audio_path}")
        
        try:
            logger.info(f"Transcribing audio: {audio_path}")
            segments, info = self.model.transcribe(
                str(audio_path),
                language=language,
                beam_size=5,
                best_of=5,
                patience=1.0,
                length_penalty=1.0,
                temperature=0.0,
                compression_ratio_threshold=2.4,
                no_speech_threshold=0.6,
                condition_on_previous_text=True,
            )
            
            for segment in segments:
                speech_segment = SpeechSegment(
                    time_range=TimeRange(
                        start=segment.start,
                        end=segment.end,
                    ),
                    text=segment.text.strip(),
                    confidence=float(segment.no_speech_prob if hasattr(segment, 'no_speech_prob') else 0.0),
                    language=info.language,
                    speaker_role=SpeakerRole.UNKNOWN,
                )
                yield speech_segment
                
            logger.info(f"Transcription completed for {audio_path}")
            
        except Exception as e:
            logger.error(f"Failed to transcribe audio: {e}")
            raise SpeechRecognitionError(f"Failed to transcribe: {e}")
    
    def detect_speaker_changes(
        self,
        segments: List[SpeechSegment],
        voice_change_threshold: float = 0.7,
    ) -> List[SpeechSegment]:
        """Detect speaker changes by analyzing voice characteristics."""
        if not segments:
            return []
        
        try:
            speaker_id = 0
            labeled_segments = []
            prev_speaker_id = None
            
            for i, segment in enumerate(segments):
                if i == 0:
                    segment.speaker_id = str(speaker_id)
                    segment.speaker_role = SpeakerRole.PRIMARY
                    prev_speaker_id = speaker_id
                else:
                    gap = segment.time_range.start - segments[i-1].time_range.end
                    
                    if gap > 1.0:
                        speaker_id += 1
                        segment.speaker_id = str(speaker_id)
                        segment.speaker_role = SpeakerRole.SECONDARY if speaker_id > 0 else SpeakerRole.PRIMARY
                    else:
                        segment.speaker_id = str(prev_speaker_id)
                        segment.speaker_role = SpeakerRole.PRIMARY if prev_speaker_id == 0 else SpeakerRole.SECONDARY
                
                prev_speaker_id = int(segment.speaker_id)
                labeled_segments.append(segment)
            
            logger.info(f"Detected {speaker_id + 1} unique speakers")
            return labeled_segments
            
        except Exception as e:
            logger.error(f"Failed to detect speaker changes: {e}")
            raise SpeechRecognitionError(f"Failed to detect speakers: {e}")
    
    def detect_emotions(
        self,
        segments: List[SpeechSegment],
    ) -> List[SpeechSegment]:
        """Detect emotions in speech segments (simple rule-based approach)."""
        try:
            emotion_keywords = {
                "excited": ["wow", "amazing", "incredible", "brilliant", "fantastic", "awesome", "great"],
                "sad": ["unfortunately", "terrible", "horrible", "bad", "awful", "sad", "disappointed"],
                "neutral": ["however", "therefore", "basically", "essentially", "actually"],
                "questioning": ["?", "what", "how", "why", "when", "where"],
                "emphatic": ["really", "very", "definitely", "absolutely", "certainly", "must"],
            }
            
            for segment in segments:
                text_lower = segment.text.lower()
                detected_emotion = None
                max_matches = 0
                
                for emotion, keywords in emotion_keywords.items():
                    matches = sum(1 for kw in keywords if kw in text_lower)
                    if matches > max_matches:
                        max_matches = matches
                        detected_emotion = emotion
                
                segment.emotion = detected_emotion if detected_emotion else "neutral"
            
            logger.info("Emotions detected for speech segments")
            return segments
            
        except Exception as e:
            logger.error(f"Failed to detect emotions: {e}")
            raise SpeechRecognitionError(f"Failed to detect emotions: {e}")
    
    def identify_repetitions(
        self,
        segments: List[SpeechSegment],
        similarity_threshold: float = 0.7,
        min_words: int = 3,
    ) -> List[tuple]:
        """Identify repeated phrases or concepts in speech."""
        try:
            from difflib import SequenceMatcher
            
            repetitions = []
            
            for i in range(len(segments)):
                for j in range(i + 1, len(segments)):
                    seg_i = segments[i].text.lower().split()
                    seg_j = segments[j].text.lower().split()
                    
                    if len(seg_i) >= min_words and len(seg_j) >= min_words:
                        matcher = SequenceMatcher(None, seg_i, seg_j)
                        ratio = matcher.ratio()
                        
                        if ratio >= similarity_threshold:
                            repetitions.append((i, j, ratio, segments[i].time_range, segments[j].time_range))
            
            logger.info(f"Identified {len(repetitions)} repetitions")
            return repetitions
            
        except Exception as e:
            logger.error(f"Failed to identify repetitions: {e}")
            raise SpeechRecognitionError(f"Failed to identify repetitions: {e}")