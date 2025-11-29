"""
Unit tests for Sound Types module.
"""

import pytest
from src.sound_types import (
    SoundType,
    AirQualityLevel,
    PurifierMode,
    FanSpeed,
    SoundEvent,
    PurifierState,
    ControlCommand,
    Suggestion
)


class TestSoundEvent:
    """Tests for SoundEvent dataclass."""

    def test_create_valid_sound_event(self):
        """Test creating a valid sound event."""
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0,
            duration=1.5,
            intensity=0.7
        )
        assert event.sound_type == SoundType.COUGHING
        assert event.confidence == 0.85
        assert event.timestamp == 1000.0
        assert event.duration == 1.5
        assert event.intensity == 0.7

    def test_sound_event_confidence_bounds(self):
        """Test that confidence must be between 0 and 1."""
        with pytest.raises(ValueError, match="Confidence"):
            SoundEvent(
                sound_type=SoundType.COUGHING,
                confidence=1.5,
                timestamp=1000.0
            )

        with pytest.raises(ValueError, match="Confidence"):
            SoundEvent(
                sound_type=SoundType.COUGHING,
                confidence=-0.1,
                timestamp=1000.0
            )

    def test_sound_event_intensity_bounds(self):
        """Test that intensity must be between 0 and 1."""
        with pytest.raises(ValueError, match="Intensity"):
            SoundEvent(
                sound_type=SoundType.COUGHING,
                confidence=0.8,
                timestamp=1000.0,
                intensity=1.5
            )

    def test_sound_event_optional_fields(self):
        """Test sound event with optional fields."""
        event = SoundEvent(
            sound_type=SoundType.SILENCE,
            confidence=0.95,
            timestamp=1000.0
        )
        assert event.duration is None
        assert event.intensity is None


class TestPurifierState:
    """Tests for PurifierState dataclass."""

    def test_create_valid_purifier_state(self):
        """Test creating a valid purifier state."""
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD,
            filter_life_percent=75.0
        )
        assert state.mode == PurifierMode.AUTO
        assert state.fan_speed == FanSpeed.MEDIUM
        assert state.is_running is True
        assert state.air_quality == AirQualityLevel.GOOD
        assert state.filter_life_percent == 75.0

    def test_purifier_state_filter_life_bounds(self):
        """Test that filter life must be between 0 and 100."""
        with pytest.raises(ValueError, match="Filter life"):
            PurifierState(
                mode=PurifierMode.AUTO,
                fan_speed=FanSpeed.MEDIUM,
                is_running=True,
                air_quality=AirQualityLevel.GOOD,
                filter_life_percent=150.0
            )

    def test_purifier_state_default_filter_life(self):
        """Test default filter life percent."""
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD
        )
        assert state.filter_life_percent == 100.0


class TestControlCommand:
    """Tests for ControlCommand dataclass."""

    def test_create_control_command(self):
        """Test creating a control command."""
        command = ControlCommand(
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.HIGH,
            turn_on=True,
            reason="Test reason",
            priority=5
        )
        assert command.target_mode == PurifierMode.TURBO
        assert command.target_fan_speed == FanSpeed.HIGH
        assert command.turn_on is True
        assert command.reason == "Test reason"
        assert command.priority == 5

    def test_control_command_defaults(self):
        """Test control command default values."""
        command = ControlCommand()
        assert command.target_mode is None
        assert command.target_fan_speed is None
        assert command.turn_on is None
        assert command.reason == ""
        assert command.priority == 1


class TestSuggestion:
    """Tests for Suggestion dataclass."""

    def test_create_suggestion(self):
        """Test creating a suggestion."""
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.8,
            timestamp=1000.0
        )
        suggestion = Suggestion(
            title="Health Alert",
            description="Coughing detected",
            action_type="health_check",
            priority=8,
            sound_event=event
        )
        assert suggestion.title == "Health Alert"
        assert suggestion.description == "Coughing detected"
        assert suggestion.action_type == "health_check"
        assert suggestion.priority == 8
        assert suggestion.sound_event == event


class TestEnumerations:
    """Tests for enumeration types."""

    def test_sound_types(self):
        """Test all sound types are accessible."""
        assert SoundType.COUGHING is not None
        assert SoundType.SNEEZING is not None
        assert SoundType.PET_ACTIVITY is not None
        assert SoundType.COOKING is not None
        assert SoundType.SILENCE is not None
        assert SoundType.UNKNOWN is not None

    def test_air_quality_levels(self):
        """Test all air quality levels are accessible."""
        assert AirQualityLevel.EXCELLENT is not None
        assert AirQualityLevel.GOOD is not None
        assert AirQualityLevel.MODERATE is not None
        assert AirQualityLevel.POOR is not None
        assert AirQualityLevel.VERY_POOR is not None
        assert AirQualityLevel.HAZARDOUS is not None

    def test_purifier_modes(self):
        """Test all purifier modes are accessible."""
        assert PurifierMode.OFF is not None
        assert PurifierMode.AUTO is not None
        assert PurifierMode.SLEEP is not None
        assert PurifierMode.TURBO is not None
        assert PurifierMode.QUIET is not None
        assert PurifierMode.PET_MODE is not None
        assert PurifierMode.BABY_MODE is not None

    def test_fan_speeds(self):
        """Test fan speed values."""
        assert FanSpeed.OFF.value == 0
        assert FanSpeed.LOW.value == 1
        assert FanSpeed.MEDIUM.value == 2
        assert FanSpeed.HIGH.value == 3
        assert FanSpeed.TURBO.value == 4
