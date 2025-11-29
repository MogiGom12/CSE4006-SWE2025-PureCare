"""
Sound Types and Classifications for Smart Home AI Purifier.

This module defines the types of sounds that can be detected
and used to control the air purifier.
"""

from enum import Enum, auto
from dataclasses import dataclass
from typing import Optional


class SoundType(Enum):
    """
    Enumeration of detectable sound types for air purifier control.
    """
    COUGHING = auto()
    SNEEZING = auto()
    PET_ACTIVITY = auto()
    COOKING = auto()
    VACUUM_CLEANING = auto()
    WINDOW_OPEN = auto()
    AIR_CONDITIONER = auto()
    SMOKING_DETECTED = auto()
    BABY_CRYING = auto()
    HEAVY_TRAFFIC = auto()
    SILENCE = auto()
    UNKNOWN = auto()


class AirQualityLevel(Enum):
    """
    Air quality levels for purifier operation.
    """
    EXCELLENT = auto()
    GOOD = auto()
    MODERATE = auto()
    POOR = auto()
    VERY_POOR = auto()
    HAZARDOUS = auto()


class PurifierMode(Enum):
    """
    Purifier operation modes.
    """
    OFF = auto()
    AUTO = auto()
    SLEEP = auto()
    TURBO = auto()
    QUIET = auto()
    NORMAL = auto()
    PET_MODE = auto()
    BABY_MODE = auto()


class FanSpeed(Enum):
    """
    Fan speed levels.
    """
    OFF = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    TURBO = 4


@dataclass
class SoundEvent:
    """
    Represents a detected sound event.
    """
    sound_type: SoundType
    confidence: float  # 0.0 to 1.0
    timestamp: float
    duration: Optional[float] = None
    intensity: Optional[float] = None  # 0.0 to 1.0

    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        if self.intensity is not None and not 0.0 <= self.intensity <= 1.0:
            raise ValueError("Intensity must be between 0.0 and 1.0")


@dataclass
class PurifierState:
    """
    Represents the current state of the air purifier.
    """
    mode: PurifierMode
    fan_speed: FanSpeed
    is_running: bool
    air_quality: AirQualityLevel
    filter_life_percent: float = 100.0
    humidity: Optional[float] = None
    temperature: Optional[float] = None

    def __post_init__(self):
        if not 0.0 <= self.filter_life_percent <= 100.0:
            raise ValueError("Filter life percent must be between 0.0 and 100.0")


@dataclass
class ControlCommand:
    """
    Represents a control command for the purifier.
    """
    target_mode: Optional[PurifierMode] = None
    target_fan_speed: Optional[FanSpeed] = None
    turn_on: Optional[bool] = None
    reason: str = ""
    priority: int = 1  # Higher number = higher priority


@dataclass
class Suggestion:
    """
    Represents a suggestion for the user.
    """
    title: str
    description: str
    action_type: str
    priority: int = 1  # Higher number = higher priority
    sound_event: Optional[SoundEvent] = None
