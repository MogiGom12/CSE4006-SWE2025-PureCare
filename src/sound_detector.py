"""
Sound Detection Module for Smart Home AI Purifier.

This module provides functionality to detect and classify sounds
from audio input for purifier control.
"""

import time
from typing import Callable, List, Optional
from dataclasses import dataclass

from .sound_types import SoundType, SoundEvent


@dataclass
class AudioFeatures:
    """
    Audio features extracted from sound samples.
    """
    amplitude: float
    frequency_dominant: float
    spectral_centroid: float
    zero_crossing_rate: float
    energy: float


class SoundClassifier:
    """
    Classifies sounds based on audio features.
    
    This classifier uses pattern matching and thresholds to identify
    different types of sounds relevant to air purifier control.
    """

    # Sound pattern configurations with typical feature ranges
    SOUND_PATTERNS = {
        SoundType.COUGHING: {
            "frequency_range": (100, 500),
            "duration_range": (0.2, 2.0),
            "energy_threshold": 0.5,
            "pattern": "burst"
        },
        SoundType.SNEEZING: {
            "frequency_range": (200, 800),
            "duration_range": (0.1, 0.5),
            "energy_threshold": 0.7,
            "pattern": "spike"
        },
        SoundType.PET_ACTIVITY: {
            "frequency_range": (200, 2000),
            "duration_range": (0.1, 5.0),
            "energy_threshold": 0.3,
            "pattern": "varied"
        },
        SoundType.COOKING: {
            "frequency_range": (100, 1000),
            "duration_range": (1.0, 300.0),
            "energy_threshold": 0.2,
            "pattern": "continuous"
        },
        SoundType.VACUUM_CLEANING: {
            "frequency_range": (50, 500),
            "duration_range": (10.0, 3600.0),
            "energy_threshold": 0.6,
            "pattern": "continuous"
        },
        SoundType.BABY_CRYING: {
            "frequency_range": (300, 600),
            "duration_range": (1.0, 60.0),
            "energy_threshold": 0.5,
            "pattern": "periodic"
        },
        SoundType.HEAVY_TRAFFIC: {
            "frequency_range": (20, 200),
            "duration_range": (2.0, 60.0),
            "energy_threshold": 0.4,
            "pattern": "continuous"
        },
    }

    def __init__(self, confidence_threshold: float = 0.6):
        """
        Initialize the sound classifier.

        Args:
            confidence_threshold: Minimum confidence level for classification.
        """
        if not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError("Confidence threshold must be between 0.0 and 1.0")
        self.confidence_threshold = confidence_threshold

    def classify(self, features: AudioFeatures, duration: float = 1.0) -> SoundEvent:
        """
        Classify audio features into a sound type.

        Args:
            features: Extracted audio features.
            duration: Duration of the audio sample in seconds.

        Returns:
            SoundEvent with the classified sound type and confidence.
        """
        best_match = SoundType.UNKNOWN
        best_confidence = 0.0

        for sound_type, pattern in self.SOUND_PATTERNS.items():
            confidence = self._calculate_match_confidence(features, duration, pattern)
            if confidence > best_confidence:
                best_confidence = confidence
                best_match = sound_type

        # If confidence is below threshold, mark as unknown
        if best_confidence < self.confidence_threshold:
            best_match = SoundType.UNKNOWN
            best_confidence = 1.0 - best_confidence  # Confidence in being unknown

        # Check for silence
        if features.energy < 0.05:
            best_match = SoundType.SILENCE
            best_confidence = 0.95

        return SoundEvent(
            sound_type=best_match,
            confidence=best_confidence,
            timestamp=time.time(),
            duration=duration,
            intensity=features.energy
        )

    def _calculate_match_confidence(
        self,
        features: AudioFeatures,
        duration: float,
        pattern: dict
    ) -> float:
        """
        Calculate confidence score for a pattern match.

        Args:
            features: Audio features to match.
            duration: Duration of the audio sample.
            pattern: Pattern configuration to match against.

        Returns:
            Confidence score between 0.0 and 1.0.
        """
        scores = []

        # Frequency match
        freq_min, freq_max = pattern["frequency_range"]
        if freq_min <= features.frequency_dominant <= freq_max:
            # Calculate how centered the frequency is in the range
            range_center = (freq_min + freq_max) / 2
            range_width = freq_max - freq_min
            freq_score = 1.0 - abs(features.frequency_dominant - range_center) / (range_width / 2)
            scores.append(max(0.0, freq_score))
        else:
            scores.append(0.0)

        # Duration match
        dur_min, dur_max = pattern["duration_range"]
        if dur_min <= duration <= dur_max:
            scores.append(0.8)
        elif duration < dur_min:
            scores.append(0.3)
        else:
            scores.append(0.5)

        # Energy threshold match
        if features.energy >= pattern["energy_threshold"]:
            energy_score = min(1.0, features.energy / pattern["energy_threshold"])
            scores.append(energy_score * 0.9)
        else:
            scores.append(features.energy / pattern["energy_threshold"] * 0.5)

        return sum(scores) / len(scores) if scores else 0.0


class SoundDetector:
    """
    Main sound detection class for the Smart Home AI Purifier.
    
    This class handles audio input processing and sound classification.
    """

    def __init__(
        self,
        classifier: Optional[SoundClassifier] = None,
        sample_rate: int = 44100,
        buffer_size: int = 1024
    ):
        """
        Initialize the sound detector.

        Args:
            classifier: Sound classifier instance. Creates default if None.
            sample_rate: Audio sample rate in Hz.
            buffer_size: Audio buffer size for processing.
        """
        self.classifier = classifier or SoundClassifier()
        self.sample_rate = sample_rate
        self.buffer_size = buffer_size
        self._listeners: List[Callable[[SoundEvent], None]] = []
        self._is_running = False
        self._last_event: Optional[SoundEvent] = None

    def add_listener(self, callback: Callable[[SoundEvent], None]) -> None:
        """
        Add a listener for sound events.

        Args:
            callback: Function to call when a sound event is detected.
        """
        if callback not in self._listeners:
            self._listeners.append(callback)

    def remove_listener(self, callback: Callable[[SoundEvent], None]) -> None:
        """
        Remove a sound event listener.

        Args:
            callback: Listener function to remove.
        """
        if callback in self._listeners:
            self._listeners.remove(callback)

    def _notify_listeners(self, event: SoundEvent) -> None:
        """
        Notify all registered listeners of a sound event.

        Args:
            event: The detected sound event.
        """
        for listener in self._listeners:
            listener(event)

    def process_audio_sample(self, audio_data: List[float]) -> Optional[SoundEvent]:
        """
        Process an audio sample and detect sounds.

        Args:
            audio_data: List of audio sample values (normalized -1.0 to 1.0).

        Returns:
            Detected SoundEvent or None if no significant sound detected.
        """
        if not audio_data:
            return None

        features = self._extract_features(audio_data)
        duration = len(audio_data) / self.sample_rate

        event = self.classifier.classify(features, duration)
        
        # Only report significant events (not silence or very low confidence unknown)
        if event.sound_type != SoundType.SILENCE:
            self._last_event = event
            self._notify_listeners(event)
            return event

        return None

    def _extract_features(self, audio_data: List[float]) -> AudioFeatures:
        """
        Extract audio features from raw audio data.

        Args:
            audio_data: Raw audio samples.

        Returns:
            AudioFeatures extracted from the audio data.
        """
        if not audio_data:
            return AudioFeatures(
                amplitude=0.0,
                frequency_dominant=0.0,
                spectral_centroid=0.0,
                zero_crossing_rate=0.0,
                energy=0.0
            )

        # Calculate amplitude (RMS)
        squared_sum = sum(x ** 2 for x in audio_data)
        rms = (squared_sum / len(audio_data)) ** 0.5
        amplitude = min(1.0, rms)

        # Calculate zero crossing rate
        zero_crossings = sum(
            1 for i in range(1, len(audio_data))
            if (audio_data[i] >= 0) != (audio_data[i-1] >= 0)
        )
        zero_crossing_rate = zero_crossings / len(audio_data)

        # Estimate dominant frequency from zero crossings
        frequency_dominant = zero_crossing_rate * self.sample_rate / 2

        # Calculate energy
        energy = sum(abs(x) for x in audio_data) / len(audio_data)

        # Spectral centroid approximation
        spectral_centroid = frequency_dominant * (1 + energy)

        return AudioFeatures(
            amplitude=amplitude,
            frequency_dominant=frequency_dominant,
            spectral_centroid=spectral_centroid,
            zero_crossing_rate=zero_crossing_rate,
            energy=energy
        )

    def simulate_sound_detection(self, sound_type: SoundType, confidence: float = 0.85) -> SoundEvent:
        """
        Simulate detection of a specific sound type for testing.

        Args:
            sound_type: Type of sound to simulate.
            confidence: Confidence level for the simulated detection.

        Returns:
            Simulated SoundEvent.
        """
        event = SoundEvent(
            sound_type=sound_type,
            confidence=confidence,
            timestamp=time.time(),
            duration=1.0,
            intensity=0.5
        )
        self._last_event = event
        self._notify_listeners(event)
        return event

    @property
    def last_event(self) -> Optional[SoundEvent]:
        """Get the last detected sound event."""
        return self._last_event

    @property
    def is_running(self) -> bool:
        """Check if the detector is currently running."""
        return self._is_running

    def start(self) -> None:
        """Start the sound detection process."""
        self._is_running = True

    def stop(self) -> None:
        """Stop the sound detection process."""
        self._is_running = False
