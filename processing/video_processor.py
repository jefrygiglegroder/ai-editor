import subprocess
import json
from pathlib import Path
from typing import Generator, Optional, Tuple
import cv2
from loguru import logger
from core.types import VideoMetadata, TimeRange
from core.exceptions import VideoProcessingError
from config.settings import Settings


class VideoProcessor:
    """Handles video file operations and frame extraction."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize video processor."""
        self.settings = settings
        self.video_settings = settings.video
    
    def get_video_metadata(self, video_path: Path) -> VideoMetadata:
        """Extract metadata from a video file using ffprobe."""
        if not video_path.exists():
            raise VideoProcessingError(f"Video file not found: {video_path}")
        
        try:
            cmd = [
                "ffprobe",
                "-v", "error",
                "-show_format",
                "-show_streams",
                "-of", "json",
                str(video_path),
            ]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode != 0:
                raise VideoProcessingError(f"ffprobe failed: {result.stderr}")
            
            data = json.loads(result.stdout)
            format_info = data.get("format", {})
            streams = data.get("streams", [])
            
            video_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
            audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
            
            duration = float(format_info.get("duration", 0))
            width = int(video_stream.get("width", 0))
            height = int(video_stream.get("height", 0))
            fps = self._parse_fps(video_stream.get("r_frame_rate", "24/1"))
            codec = video_stream.get("codec_name", "unknown")
            audio_codec = audio_stream.get("codec_name", "unknown")
            sample_rate = int(audio_stream.get("sample_rate", 44100))
            channels = int(audio_stream.get("channels", 2))
            bitrate = int(format_info.get("bit_rate", 0)) // 1000
            file_size = video_path.stat().st_size / (1024 * 1024)
            
            metadata = VideoMetadata(
                file_path=video_path,
                duration_seconds=duration,
                width=width,
                height=height,
                fps=fps,
                codec=codec,
                audio_codec=audio_codec,
                sample_rate=sample_rate,
                channels=channels,
                bitrate_kbps=bitrate,
                file_size_mb=file_size,
            )
            
            logger.info(f"Extracted metadata for {video_path}: {duration:.1f}s, {width}x{height}@{fps:.1f}fps")
            return metadata
            
        except Exception as e:
            logger.error(f"Failed to extract video metadata: {e}")
            raise VideoProcessingError(f"Failed to extract metadata: {e}")
    
    @staticmethod
    def _parse_fps(fps_str: str) -> float:
        """Parse fps from format like '24/1' or '30000/1001'."""
        try:
            if "/" in fps_str:
                num, den = fps_str.split("/")
                return float(num) / float(den)
            return float(fps_str)
        except Exception:
            return 24.0
    
    def extract_frames(
        self,
        video_path: Path,
        output_dir: Path,
        time_range: Optional[TimeRange] = None,
        interval_seconds: Optional[float] = None,
    ) -> Generator[Tuple[int, Path], None, None]:
        """Extract frames from video at specified intervals."""
        if not video_path.exists():
            raise VideoProcessingError(f"Video file not found: {video_path}")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        interval_seconds = interval_seconds or self.video_settings.frame_extraction_interval
        
        try:
            metadata = self.get_video_metadata(video_path)
            start_time = time_range.start if time_range else 0
            end_time = time_range.end if time_range else metadata.duration_seconds
            
            fps = metadata.fps
            scale = self.video_settings.resolution_scale
            scale_filter = f"scale=trunc(iw*{scale}/2)*2:trunc(ih*{scale}/2)*2"
            
            cmd = [
                "ffmpeg",
                "-i", str(video_path),
                "-ss", str(start_time),
                "-to", str(end_time),
                "-vf", f"{scale_filter},fps=1/{interval_seconds}",
                "-q:v", "2",
                str(output_dir / "frame_%06d.jpg"),
            ]
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            
            frame_num = 0
            for frame_file in sorted(output_dir.glob("frame_*.jpg")):
                yield frame_num, frame_file
                frame_num += 1
            
            process.wait(timeout=600)
            if process.returncode != 0:
                raise VideoProcessingError(f"ffmpeg failed: {process.stderr}")
            
            logger.info(f"Extracted {frame_num} frames from {video_path}")
            
        except Exception as e:
            logger.error(f"Failed to extract frames: {e}")
            raise VideoProcessingError(f"Failed to extract frames: {e}")
    
    def extract_audio(
        self,
        video_path: Path,
        output_path: Path,
        time_range: Optional[TimeRange] = None,
    ) -> Path:
        """Extract audio from video file."""
        if not video_path.exists():
            raise VideoProcessingError(f"Video file not found: {video_path}")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            metadata = self.get_video_metadata(video_path)
            start_time = time_range.start if time_range else 0
            end_time = time_range.end if time_range else metadata.duration_seconds
            
            cmd = [
                "ffmpeg",
                "-i", str(video_path),
                "-ss", str(start_time),
                "-to", str(end_time),
                "-q:a", "0",
                "-map", "a",
                "-acodec", "libmp3lame",
                "-ab", "192k",
                str(output_path),
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            if result.returncode != 0:
                raise VideoProcessingError(f"Audio extraction failed: {result.stderr}")
            
            logger.info(f"Extracted audio to {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Failed to extract audio: {e}")
            raise VideoProcessingError(f"Failed to extract audio: {e}")
    
    def split_into_chunks(
        self,
        video_path: Path,
        chunk_duration: float,
        output_dir: Path,
    ) -> Generator[Tuple[int, Path], None, None]:
        """Split video into chunks of specified duration."""
        if not video_path.exists():
            raise VideoProcessingError(f"Video file not found: {video_path}")
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            metadata = self.get_video_metadata(video_path)
            total_duration = metadata.duration_seconds
            num_chunks = int((total_duration + chunk_duration - 1) / chunk_duration)
            
            for chunk_num in range(num_chunks):
                start_time = chunk_num * chunk_duration
                end_time = min((chunk_num + 1) * chunk_duration, total_duration)
                
                chunk_path = output_dir / f"chunk_{chunk_num:03d}.mp4"
                
                cmd = [
                    "ffmpeg",
                    "-i", str(video_path),
                    "-ss", str(start_time),
                    "-to", str(end_time),
                    "-c:v", self.video_settings.codec,
                    "-c:a", "aac",
                    str(chunk_path),
                ]
                
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                
                if result.returncode != 0:
                    raise VideoProcessingError(f"Chunk creation failed: {result.stderr}")
                
                yield chunk_num, chunk_path
            
            logger.info(f"Split video into {num_chunks} chunks")
            
        except Exception as e:
            logger.error(f"Failed to split video: {e}")
            raise VideoProcessingError(f"Failed to split video: {e}")