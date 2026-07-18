import cv2
import numpy as np
from pathlib import Path
from typing import List, Tuple, Generator, Optional
from ultralytics import YOLO
from loguru import logger
from core.types import ObjectDetection, SceneDetection, TimeRange
from core.exceptions import VideoProcessingError
from config.settings import Settings


class VisionProcessor:
    """Handles object detection, scene detection, and motion analysis."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize vision processor."""
        self.settings = settings
        self.model_settings = settings.models
        
        try:
            model_size = self.model_settings.yolo_model_size
            device = self.model_settings.device
            logger.info(f"Loading YOLO model: {model_size}")
            self.yolo_model = YOLO(f"yolov8{model_size}.pt")
            logger.info("YOLO model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise VideoProcessingError(f"Failed to load YOLO model: {e}")
    
    def detect_objects(
        self,
        frame: np.ndarray,
        frame_number: int,
        confidence_threshold: float = 0.5,
    ) -> List[ObjectDetection]:
        """Detect objects in a frame using YOLO."""
        try:
            results = self.yolo_model(frame, conf=confidence_threshold, verbose=False)
            detections = []
            
            for result in results:
                for box in result.boxes:
                    detection = ObjectDetection(
                        frame_number=frame_number,
                        class_name=result.names[int(box.cls)],
                        confidence=float(box.conf),
                        bounding_box=(
                            float(box.xyxy[0][0]),
                            float(box.xyxy[0][1]),
                            float(box.xyxy[0][2]),
                            float(box.xyxy[0][3]),
                        ),
                    )
                    detections.append(detection)
            
            return detections
            
        except Exception as e:
            logger.error(f"Failed to detect objects: {e}")
            raise VideoProcessingError(f"Failed to detect objects: {e}")
    
    def detect_scene_cuts(
        self,
        frame_sequence: List[np.ndarray],
        threshold: float = 27.0,
    ) -> List[SceneDetection]:
        """Detect scene cuts using frame difference analysis."""
        try:
            if len(frame_sequence) < 2:
                return []
            
            scene_cuts = []
            prev_frame_gray = cv2.cvtColor(frame_sequence[0], cv2.COLOR_BGR2GRAY)
            
            for idx in range(1, len(frame_sequence)):
                current_frame = frame_sequence[idx]
                current_frame_gray = cv2.cvtColor(current_frame, cv2.COLOR_BGR2GRAY)
                
                diff = cv2.absdiff(prev_frame_gray, current_frame_gray)
                mean_diff = np.mean(diff)
                
                if mean_diff > threshold:
                    scene_cut = SceneDetection(
                        time_range=TimeRange(
                            start=float(idx - 1),
                            end=float(idx),
                        ),
                        shot_type="cut",
                        confidence=min(mean_diff / 100.0, 1.0),
                    )
                    scene_cuts.append(scene_cut)
                
                prev_frame_gray = current_frame_gray
            
            logger.info(f"Detected {len(scene_cuts)} scene cuts")
            return scene_cuts
            
        except Exception as e:
            logger.error(f"Failed to detect scene cuts: {e}")
            raise VideoProcessingError(f"Failed to detect cuts: {e}")
    
    def calculate_motion_level(
        self,
        frame1: np.ndarray,
        frame2: np.ndarray,
    ) -> float:
        """Calculate motion level between two frames."""
        try:
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
            
            flow = cv2.calcOpticalFlowFarneback(
                gray1, gray2,
                None,
                pyr_scale=0.5,
                levels=3,
                winsize=15,
                iterations=3,
                n8=True,
                poly_n=5,
                poly_sigma=1.2,
                flags=0,
            )
            
            magnitude, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            motion_level = np.mean(magnitude)
            
            return float(motion_level)
            
        except Exception as e:
            logger.error(f"Failed to calculate motion: {e}")
            raise VideoProcessingError(f"Failed to calculate motion: {e}")
    
    def analyze_visual_variety(
        self,
        frame_sequence: List[np.ndarray],
        window_size: int = 5,
    ) -> List[Tuple[int, float]]:
        """Analyze visual variety across frames."""
        try:
            variety_scores = []
            
            for i in range(len(frame_sequence) - window_size):
                window = frame_sequence[i:i + window_size]
                motion_levels = []
                
                for j in range(len(window) - 1):
                    motion = self.calculate_motion_level(window[j], window[j + 1])
                    motion_levels.append(motion)
                
                avg_motion = np.mean(motion_levels) if motion_levels else 0.0
                variety_scores.append((i, float(avg_motion)))
            
            logger.debug(f"Analyzed visual variety for {len(variety_scores)} windows")
            return variety_scores
            
        except Exception as e:
            logger.error(f"Failed to analyze visual variety: {e}")
            raise VideoProcessingError(f"Failed to analyze variety: {e}")
    
    def detect_static_shots(
        self,
        frame_sequence: List[np.ndarray],
        motion_threshold: float = 2.0,
        min_frames: int = 10,
    ) -> List[TimeRange]:
        """Detect static shots with minimal motion."""
        try:
            static_ranges = []
            motion_levels = []
            
            for i in range(len(frame_sequence) - 1):
                motion = self.calculate_motion_level(frame_sequence[i], frame_sequence[i + 1])
                motion_levels.append(motion)
            
            is_static = np.array(motion_levels) < motion_threshold
            
            start = None
            for i, static in enumerate(is_static):
                if static and start is None:
                    start = i
                elif not static and start is not None:
                    if (i - start) >= min_frames:
                        static_ranges.append(TimeRange(float(start), float(i)))
                    start = None
            
            if start is not None and (len(is_static) - start) >= min_frames:
                static_ranges.append(TimeRange(float(start), float(len(is_static))))
            
            logger.info(f"Detected {len(static_ranges)} static shots")
            return static_ranges
            
        except Exception as e:
            logger.error(f"Failed to detect static shots: {e}")
            raise VideoProcessingError(f"Failed to detect static shots: {e}")