from pathlib import Path
from typing import List, Optional
import cv2
import numpy as np
from loguru import logger
from core.types import SceneDetection, TimeRange
from core.exceptions import VideoProcessingError
from config.settings import Settings


class SceneDetector:
    """Detects scene changes and transitions in video."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize scene detector."""
        self.settings = settings
    
    def detect_scenes_from_frames(
        self,
        frame_generator,
        fps: float,
        threshold: float = 27.0,
        min_scene_duration: float = 0.5,
    ):
        """Detect scenes from frame generator."""
        try:
            scenes = []
            prev_frame = None
            prev_time = 0
            frame_idx = 0
            
            for frame_idx, frame in enumerate(frame_generator):
                current_time = frame_idx / fps
                
                if prev_frame is not None:
                    prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
                    current_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    
                    diff = cv2.absdiff(prev_gray, current_gray)
                    mean_diff = np.mean(diff)
                    
                    if mean_diff > threshold:
                        min_duration = current_time - prev_time
                        if min_duration >= min_scene_duration:
                            scene = SceneDetection(
                                time_range=TimeRange(
                                    start=prev_time,
                                    end=current_time,
                                ),
                                shot_type="cut",
                                confidence=min(mean_diff / 100.0, 1.0),
                                motion_level=float(mean_diff),
                            )
                            scenes.append(scene)
                            prev_time = current_time
                
                prev_frame = frame
            
            if prev_frame is not None:
                final_time = frame_idx / fps
                if final_time - prev_time >= min_scene_duration:
                    scene = SceneDetection(
                        time_range=TimeRange(
                            start=prev_time,
                            end=final_time,
                        ),
                        shot_type="end",
                        confidence=1.0,
                        motion_level=0.0,
                    )
                    scenes.append(scene)
            
            logger.info(f"Detected {len(scenes)} scenes")
            return scenes
            
        except Exception as e:
            logger.error(f"Failed to detect scenes: {e}")
            raise VideoProcessingError(f"Failed to detect scenes: {e}")
    
    def smooth_detections(
        self,
        detections: List[SceneDetection],
        merge_threshold_seconds: float = 0.5,
    ) -> List[SceneDetection]:
        """Smooth scene detections by merging nearby cuts."""
        if not detections:
            return []
        
        try:
            smoothed = []
            current = detections[0]
            
            for detection in detections[1:]:
                gap = detection.time_range.start - current.time_range.end
                
                if gap < merge_threshold_seconds:
                    current = SceneDetection(
                        time_range=TimeRange(
                            start=current.time_range.start,
                            end=detection.time_range.end,
                        ),
                        shot_type=current.shot_type,
                        confidence=max(current.confidence, detection.confidence),
                        motion_level=max(current.motion_level, detection.motion_level),
                    )
                else:
                    smoothed.append(current)
                    current = detection
            
            smoothed.append(current)
            logger.info(f"Smoothed detections: {len(detections)} -> {len(smoothed)}")
            return smoothed
            
        except Exception as e:
            logger.error(f"Failed to smooth detections: {e}")
            raise VideoProcessingError(f"Failed to smooth: {e}")