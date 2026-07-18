import librosa
import numpy as np
from pathlib import Path
from typing import Generator, Optional, Tuple, List
import soundfile as sf
from loguru import logger
from core.types import AudioAnalysis, TimeRange
from core.exceptions import AudioProcessingError
from config.settings import Settings


class AudioProcessor:
    """Handles audio extraction, analysis, and processing."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize audio processor."""
        self.settings = settings
        self.audio_settings = settings.audio
    
    def load_audio(self, audio_path: Path) -> Tuple[np.ndarray, int]:
        """Load audio file and return waveform and sample rate."""
        if not audio_path.exists():
            raise AudioProcessingError(f"Audio file not found: {audio_path}")
        
        try:
            y, sr = librosa.load(
                str(audio_path),
                sr=self.audio_settings.sample_rate,
                mono=self.audio_settings.mono,
            )
            logger.debug(f"Loaded audio: {audio_path}, shape={y.shape}, sr={sr}")
            return y, sr
        except Exception as e:
            logger.error(f"Failed to load audio: {e}")
            raise AudioProcessingError(f"Failed to load audio: {e}")
    
    def detect_silence(
        self,
        y: np.ndarray,
        sr: int,
        threshold_db: float = -40.0,
        min_duration_seconds: float = 0.5,
    ) -> List[TimeRange]:
        """Detect silent segments in audio."""
        try:
            S = librosa.feature.melspectrogram(y=y, sr=sr)
            S_db = librosa.power_to_db(S, ref=np.max)
            energy = np.mean(S_db, axis=0)
            
            frames_per_second = sr / len(energy)
            threshold_frames = int(min_duration_seconds * frames_per_second)
            
            is_silent = energy < threshold_db
            silent_ranges = []
            
            start = None
            for i, silent in enumerate(is_silent):
                if silent and start is None:
                    start = i
                elif not silent and start is not None:
                    duration_frames = i - start
                    if duration_frames >= threshold_frames:
                        start_time = start / frames_per_second
                        end_time = i / frames_per_second
                        silent_ranges.append(TimeRange(start_time, end_time))
                    start = None
            
            if start is not None:
                duration_frames = len(is_silent) - start
                if duration_frames >= threshold_frames:
                    start_time = start / frames_per_second
                    end_time = len(is_silent) / frames_per_second
                    silent_ranges.append(TimeRange(start_time, end_time))
            
            logger.info(f"Detected {len(silent_ranges)} silent segments")
            return silent_ranges
            
        except Exception as e:
            logger.error(f"Failed to detect silence: {e}")
            raise AudioProcessingError(f"Failed to detect silence: {e}")
    
    def detect_ambient_sound(
        self,
        y: np.ndarray,
        sr: int,
        threshold_percentile: float = 25.0,
    ) -> List[TimeRange]:
        """Detect ambient sound segments (consistent background noise)."""
        try:
            hop_length = 512
            S = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop_length)
            S_db = librosa.power_to_db(S, ref=np.max)
            energy = np.mean(S_db, axis=0)
            
            variance = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
            variance_smoothed = np.convolve(variance, np.ones(10)/10, mode='same')
            
            variance_threshold = np.percentile(variance_smoothed, threshold_percentile)
            is_ambient = variance_smoothed < variance_threshold
            
            frames_per_second = sr / hop_length
            min_duration_frames = int(0.5 * frames_per_second)
            
            ambient_ranges = []
            start = None
            
            for i, ambient in enumerate(is_ambient):
                if ambient and start is None:
                    start = i
                elif not ambient and start is not None:
                    if (i - start) >= min_duration_frames:
                        start_time = start / frames_per_second
                        end_time = i / frames_per_second
                        ambient_ranges.append(TimeRange(start_time, end_time))
                    start = None
            
            if start is not None:
                if (len(is_ambient) - start) >= min_duration_frames:
                    start_time = start / frames_per_second
                    end_time = len(is_ambient) / frames_per_second
                    ambient_ranges.append(TimeRange(start_time, end_time))
            
            logger.info(f"Detected {len(ambient_ranges)} ambient segments")
            return ambient_ranges
            
        except Exception as e:
            logger.error(f"Failed to detect ambient sound: {e}")
            raise AudioProcessingError(f"Failed to detect ambient: {e}")
    
    def analyze_audio_chunks(
        self,
        y: np.ndarray,
        sr: int,
        chunk_duration_seconds: float = 1.0,
    ) -> Generator[AudioAnalysis, None, None]:
        """Analyze audio in chunks and generate AudioAnalysis objects."""
        try:
            chunk_samples = int(chunk_duration_seconds * sr)
            num_chunks = int(np.ceil(len(y) / chunk_samples))
            
            silent_ranges = self.detect_silence(y, sr)
            ambient_ranges = self.detect_ambient_sound(y, sr)
            
            for chunk_idx in range(num_chunks):
                start_sample = chunk_idx * chunk_samples
                end_sample = min((chunk_idx + 1) * chunk_samples, len(y))
                chunk = y[start_sample:end_sample]
                
                start_time = start_sample / sr
                end_time = end_sample / sr
                time_range = TimeRange(start_time, end_time)
                
                is_silent = any(
                    silent.overlaps(time_range)
                    for silent in silent_ranges
                )
                
                is_ambient = any(
                    ambient.overlaps(time_range)
                    for ambient in ambient_ranges
                )
                
                energy = float(np.mean(np.abs(chunk)))
                
                S = librosa.feature.melspectrogram(y=chunk, sr=sr)
                S_db = librosa.power_to_db(S, ref=np.max)
                freq_peaks = list(np.argsort(np.mean(S_db, axis=1))[-5:][::-1])
                
                analysis = AudioAnalysis(
                    time_range=time_range,
                    is_silent=is_silent,
                    is_ambient=is_ambient,
                    sound_type="ambient" if is_ambient else "speech" if energy > 0.01 else "silence",
                    energy_level=float(np.sqrt(np.mean(chunk**2))),
                    frequency_peaks=[float(f) for f in freq_peaks],
                )
                
                yield analysis
                
        except Exception as e:
            logger.error(f"Failed to analyze audio chunks: {e}")
            raise AudioProcessingError(f"Failed to analyze chunks: {e}")
    
    def extract_mfcc_features(
        self,
        y: np.ndarray,
        sr: int,
        n_mfcc: int = 13,
    ) -> np.ndarray:
        """Extract MFCC features for speech analysis."""
        try:
            mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
            mfcc_mean = np.mean(mfcc, axis=1)
            logger.debug(f"Extracted MFCC features: shape={mfcc.shape}")
            return mfcc_mean
        except Exception as e:
            logger.error(f"Failed to extract MFCC: {e}")
            raise AudioProcessingError(f"Failed to extract MFCC: {e}")
    
    def detect_speech_energy_peaks(
        self,
        y: np.ndarray,
        sr: int,
        threshold_percentile: float = 75.0,
    ) -> List[TimeRange]:
        """Detect high-energy speech segments."""
        try:
            hop_length = 512
            S = librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop_length)
            S_db = librosa.power_to_db(S, ref=np.max)
            energy = np.mean(S_db, axis=0)
            
            threshold = np.percentile(energy, threshold_percentile)
            is_speech = energy > threshold
            
            frames_per_second = sr / hop_length
            min_duration_frames = int(0.1 * frames_per_second)
            
            speech_ranges = []
            start = None
            
            for i, speech in enumerate(is_speech):
                if speech and start is None:
                    start = i
                elif not speech and start is not None:
                    if (i - start) >= min_duration_frames:
                        start_time = start / frames_per_second
                        end_time = i / frames_per_second
                        speech_ranges.append(TimeRange(start_time, end_time))
                    start = None
            
            if start is not None:
                if (len(is_speech) - start) >= min_duration_frames:
                    start_time = start / frames_per_second
                    end_time = len(is_speech) / frames_per_second
                    speech_ranges.append(TimeRange(start_time, end_time))
            
            logger.info(f"Detected {len(speech_ranges)} speech energy peaks")
            return speech_ranges
            
        except Exception as e:
            logger.error(f"Failed to detect speech peaks: {e}")
            raise AudioProcessingError(f"Failed to detect speech: {e}")