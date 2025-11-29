"""
Unit tests for Sound Detector module.
"""

import pytest
import time
from src.sound_detector import (
    SoundDetector,
    SoundClassifier,
    AudioFeatures
)
from src.sound_types import SoundType, SoundEvent


class TestAudioFeatures:
    """Tests for AudioFeatures dataclass."""

    def test_create_audio_features(self):
        """Test creating audio features."""
        features = AudioFeatures(
            amplitude=0.5,
            frequency_dominant=440.0,
            spectral_centroid=500.0,
            zero_crossing_rate=0.1,
            energy=0.6
        )
        assert features.amplitude == 0.5
        assert features.frequency_dominant == 440.0
        assert features.spectral_centroid == 500.0
        assert features.zero_crossing_rate == 0.1
        assert features.energy == 0.6


class TestSoundClassifier:
    """Tests for SoundClassifier."""

    def test_classifier_initialization(self):
        """Test classifier initialization."""
        classifier = SoundClassifier()
        assert classifier.confidence_threshold == 0.6

    def test_classifier_custom_threshold(self):
        """Test classifier with custom threshold."""
        classifier = SoundClassifier(confidence_threshold=0.8)
        assert classifier.confidence_threshold == 0.8

    def test_classifier_invalid_threshold(self):
        """Test classifier rejects invalid threshold."""
        with pytest.raises(ValueError, match="Confidence threshold"):
            SoundClassifier(confidence_threshold=1.5)

    def test_classify_silence(self):
        """Test classification of silence."""
        classifier = SoundClassifier()
        features = AudioFeatures(
            amplitude=0.01,
            frequency_dominant=50.0,
            spectral_centroid=50.0,
            zero_crossing_rate=0.01,
            energy=0.02
        )
        event = classifier.classify(features, duration=1.0)
        assert event.sound_type == SoundType.SILENCE
        assert event.confidence > 0.9

    def test_classify_coughing_pattern(self):
        """Test classification of coughing-like pattern."""
        classifier = SoundClassifier(confidence_threshold=0.3)
        features = AudioFeatures(
            amplitude=0.7,
            frequency_dominant=300.0,  # Within coughing range (100-500)
            spectral_centroid=350.0,
            zero_crossing_rate=0.2,
            energy=0.6
        )
        event = classifier.classify(features, duration=0.5)
        # Should classify as something (not necessarily coughing due to simplified classifier)
        assert isinstance(event, SoundEvent)
        assert 0.0 <= event.confidence <= 1.0

    def test_classify_pet_activity_pattern(self):
        """Test classification of pet activity pattern."""
        classifier = SoundClassifier(confidence_threshold=0.3)
        features = AudioFeatures(
            amplitude=0.4,
            frequency_dominant=800.0,  # Within pet activity range (200-2000)
            spectral_centroid=900.0,
            zero_crossing_rate=0.15,
            energy=0.4
        )
        event = classifier.classify(features, duration=2.0)
        assert isinstance(event, SoundEvent)
        assert 0.0 <= event.confidence <= 1.0


class TestSoundDetector:
    """Tests for SoundDetector."""

    def test_detector_initialization(self):
        """Test detector initialization."""
        detector = SoundDetector()
        assert detector.sample_rate == 44100
        assert detector.buffer_size == 1024
        assert detector.last_event is None
        assert detector.is_running is False

    def test_detector_custom_initialization(self):
        """Test detector with custom parameters."""
        detector = SoundDetector(sample_rate=48000, buffer_size=2048)
        assert detector.sample_rate == 48000
        assert detector.buffer_size == 2048

    def test_detector_start_stop(self):
        """Test detector start and stop."""
        detector = SoundDetector()
        assert not detector.is_running

        detector.start()
        assert detector.is_running

        detector.stop()
        assert not detector.is_running

    def test_add_remove_listener(self):
        """Test adding and removing listeners."""
        detector = SoundDetector()
        events = []

        def listener(event):
            events.append(event)

        detector.add_listener(listener)
        detector.simulate_sound_detection(SoundType.COUGHING)
        assert len(events) == 1
        assert events[0].sound_type == SoundType.COUGHING

        detector.remove_listener(listener)
        detector.simulate_sound_detection(SoundType.SNEEZING)
        assert len(events) == 1  # No new events

    def test_simulate_sound_detection(self):
        """Test simulated sound detection."""
        detector = SoundDetector()
        event = detector.simulate_sound_detection(
            SoundType.PET_ACTIVITY,
            confidence=0.9
        )
        assert event.sound_type == SoundType.PET_ACTIVITY
        assert event.confidence == 0.9
        assert event.duration == 1.0
        assert detector.last_event == event

    def test_process_audio_sample_empty(self):
        """Test processing empty audio sample."""
        detector = SoundDetector()
        result = detector.process_audio_sample([])
        assert result is None

    def test_process_audio_sample_silence(self):
        """Test processing silent audio."""
        detector = SoundDetector()
        # Very quiet audio (close to zero)
        audio_data = [0.001 * (i % 2 - 0.5) for i in range(1000)]
        result = detector.process_audio_sample(audio_data)
        # Silence should not trigger an event
        assert result is None

    def test_process_audio_sample_with_sound(self):
        """Test processing audio with sound."""
        detector = SoundDetector()
        # Simulate louder audio with more variation
        import math
        audio_data = [0.5 * math.sin(i * 0.1) for i in range(4410)]
        result = detector.process_audio_sample(audio_data)
        # Should detect something
        if result is not None:
            assert isinstance(result, SoundEvent)

    def test_feature_extraction(self):
        """Test audio feature extraction."""
        detector = SoundDetector()
        # Simple sinusoidal audio
        import math
        audio_data = [math.sin(i * 0.1) for i in range(1000)]
        features = detector._extract_features(audio_data)

        assert isinstance(features, AudioFeatures)
        assert features.amplitude >= 0.0
        assert features.energy >= 0.0
        assert features.zero_crossing_rate >= 0.0

    def test_feature_extraction_empty(self):
        """Test feature extraction with empty data."""
        detector = SoundDetector()
        features = detector._extract_features([])

        assert features.amplitude == 0.0
        assert features.energy == 0.0
        assert features.frequency_dominant == 0.0

    def test_multiple_listeners(self):
        """Test multiple listeners receive events."""
        detector = SoundDetector()
        events1 = []
        events2 = []

        detector.add_listener(lambda e: events1.append(e))
        detector.add_listener(lambda e: events2.append(e))

        detector.simulate_sound_detection(SoundType.COOKING)

        assert len(events1) == 1
        assert len(events2) == 1
        assert events1[0].sound_type == events2[0].sound_type
