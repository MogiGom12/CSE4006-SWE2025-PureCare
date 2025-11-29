"""
Unit tests for Control Generator module.
"""

import pytest
from src.control_generator import ControlGenerator, ControlRule
from src.sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    PurifierMode,
    FanSpeed,
    AirQualityLevel,
    ControlCommand
)


class TestControlGenerator:
    """Tests for ControlGenerator."""

    def test_generator_initialization(self):
        """Test generator initialization with default rules."""
        generator = ControlGenerator()
        assert len(generator.rules) > 0

    def test_generator_custom_rules(self):
        """Test generator with custom rules."""
        custom_rules = [
            ControlRule(
                sound_type=SoundType.COUGHING,
                target_mode=PurifierMode.TURBO,
                target_fan_speed=FanSpeed.TURBO,
                min_confidence=0.5,
                priority=10,
                reason_template="Custom coughing rule"
            )
        ]
        generator = ControlGenerator(rules=custom_rules)
        assert len(generator.rules) == 1
        assert generator.rules[SoundType.COUGHING].priority == 10

    def test_generate_control_for_coughing(self):
        """Test control generation for coughing."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0
        )
        command = generator.generate_control(event)

        assert command is not None
        assert command.target_mode == PurifierMode.TURBO
        assert command.target_fan_speed == FanSpeed.HIGH
        assert command.turn_on is True
        assert "Coughing" in command.reason

    def test_generate_control_for_sneezing(self):
        """Test control generation for sneezing."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.SNEEZING,
            confidence=0.8,
            timestamp=1000.0
        )
        command = generator.generate_control(event)

        assert command is not None
        assert command.target_mode == PurifierMode.TURBO
        assert "Sneezing" in command.reason

    def test_generate_control_for_pet_activity(self):
        """Test control generation for pet activity."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.PET_ACTIVITY,
            confidence=0.75,
            timestamp=1000.0
        )
        command = generator.generate_control(event)

        assert command is not None
        assert command.target_mode == PurifierMode.PET_MODE
        assert "Pet" in command.reason

    def test_generate_control_for_baby_crying(self):
        """Test control generation for baby crying."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.BABY_CRYING,
            confidence=0.85,
            timestamp=1000.0
        )
        command = generator.generate_control(event)

        assert command is not None
        assert command.target_mode == PurifierMode.BABY_MODE
        assert command.target_fan_speed == FanSpeed.LOW
        assert "Baby" in command.reason

    def test_generate_control_for_vacuum(self):
        """Test control generation for vacuum cleaning."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.VACUUM_CLEANING,
            confidence=0.8,
            timestamp=1000.0
        )
        command = generator.generate_control(event)

        assert command is not None
        assert command.target_mode == PurifierMode.TURBO
        assert command.target_fan_speed == FanSpeed.TURBO

    def test_no_control_for_unknown_sound(self):
        """Test no control generated for unknown sound."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.UNKNOWN,
            confidence=0.9,
            timestamp=1000.0
        )
        command = generator.generate_control(event)
        assert command is None

    def test_no_control_for_low_confidence(self):
        """Test no control generated for low confidence."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.3,  # Below threshold
            timestamp=1000.0
        )
        command = generator.generate_control(event)
        assert command is None

    def test_no_control_when_already_optimal(self):
        """Test no control generated when state is already optimal."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0
        )
        current_state = PurifierState(
            mode=PurifierMode.TURBO,
            fan_speed=FanSpeed.HIGH,
            is_running=True,
            air_quality=AirQualityLevel.GOOD
        )
        command = generator.generate_control(event, current_state)
        assert command is None

    def test_control_when_purifier_off(self):
        """Test control generated when purifier is off."""
        generator = ControlGenerator()
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0
        )
        current_state = PurifierState(
            mode=PurifierMode.OFF,
            fan_speed=FanSpeed.OFF,
            is_running=False,
            air_quality=AirQualityLevel.POOR
        )
        command = generator.generate_control(event, current_state)
        assert command is not None
        assert command.turn_on is True

    def test_prioritize_commands(self):
        """Test command prioritization."""
        generator = ControlGenerator()
        commands = [
            ControlCommand(priority=5, reason="Low priority"),
            ControlCommand(priority=10, reason="High priority"),
            ControlCommand(priority=3, reason="Lowest priority")
        ]
        result = generator.prioritize_commands(commands)
        assert result is not None
        assert result.priority == 10
        assert result.reason == "High priority"

    def test_prioritize_empty_commands(self):
        """Test prioritization with empty list."""
        generator = ControlGenerator()
        result = generator.prioritize_commands([])
        assert result is None

    def test_add_rule(self):
        """Test adding a custom rule."""
        generator = ControlGenerator()
        new_rule = ControlRule(
            sound_type=SoundType.UNKNOWN,  # Override unknown
            target_mode=PurifierMode.NORMAL,
            target_fan_speed=FanSpeed.MEDIUM,
            min_confidence=0.5,
            priority=1,
            reason_template="Custom unknown rule"
        )
        generator.add_rule(new_rule)
        assert generator.get_rule(SoundType.UNKNOWN) == new_rule

    def test_remove_rule(self):
        """Test removing a rule."""
        generator = ControlGenerator()
        removed = generator.remove_rule(SoundType.COUGHING)
        assert removed is not None
        assert generator.get_rule(SoundType.COUGHING) is None

    def test_get_rule(self):
        """Test getting a rule."""
        generator = ControlGenerator()
        rule = generator.get_rule(SoundType.COUGHING)
        assert rule is not None
        assert rule.sound_type == SoundType.COUGHING

    def test_get_nonexistent_rule(self):
        """Test getting a nonexistent rule."""
        generator = ControlGenerator()
        generator.remove_rule(SoundType.COUGHING)
        rule = generator.get_rule(SoundType.COUGHING)
        assert rule is None
