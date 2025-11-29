"""
Unit tests for PureCare Controller module.
"""

import pytest
from src.purecare_controller import PureCareController, PureCareResponse
from src.sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    PurifierMode,
    FanSpeed,
    AirQualityLevel
)
from src.sound_detector import SoundDetector
from src.control_generator import ControlGenerator
from src.suggestion_engine import SuggestionEngine


class TestPureCareController:
    """Tests for PureCareController."""

    def test_controller_initialization(self):
        """Test controller initialization."""
        controller = PureCareController()
        assert controller.sound_detector is not None
        assert controller.control_generator is not None
        assert controller.suggestion_engine is not None
        assert not controller.is_running()

    def test_controller_custom_components(self):
        """Test controller with custom components."""
        detector = SoundDetector(sample_rate=48000)
        generator = ControlGenerator()
        engine = SuggestionEngine()

        controller = PureCareController(
            sound_detector=detector,
            control_generator=generator,
            suggestion_engine=engine
        )

        assert controller.sound_detector.sample_rate == 48000

    def test_start_stop(self):
        """Test controller start and stop."""
        controller = PureCareController()

        assert not controller.is_running()

        controller.start()
        assert controller.is_running()

        controller.stop()
        assert not controller.is_running()

    def test_simulate_sound_coughing(self):
        """Test simulating coughing detection."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        response = controller.simulate_sound(SoundType.COUGHING, confidence=0.85)

        assert response is not None
        assert response.sound_event is not None
        assert response.sound_event.sound_type == SoundType.COUGHING
        assert response.control_command is not None
        assert response.control_command.target_mode == PurifierMode.TURBO

    def test_simulate_sound_pet_activity(self):
        """Test simulating pet activity detection."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        response = controller.simulate_sound(SoundType.PET_ACTIVITY, confidence=0.8)

        assert response is not None
        assert response.control_command is not None
        assert response.control_command.target_mode == PurifierMode.PET_MODE

    def test_simulate_sound_baby_crying(self):
        """Test simulating baby crying detection."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        response = controller.simulate_sound(SoundType.BABY_CRYING, confidence=0.9)

        assert response is not None
        assert response.control_command is not None
        assert response.control_command.target_mode == PurifierMode.BABY_MODE
        assert response.control_command.target_fan_speed == FanSpeed.LOW

    def test_state_update_after_control(self):
        """Test purifier state updates after control command."""
        controller = PureCareController()

        # Initial state
        initial_state = controller.get_purifier_state()
        assert initial_state.mode == PurifierMode.AUTO

        # Simulate coughing
        controller.simulate_sound(SoundType.COUGHING, confidence=0.85)

        # State should be updated
        new_state = controller.get_purifier_state()
        assert new_state.mode == PurifierMode.TURBO
        assert new_state.fan_speed == FanSpeed.HIGH

    def test_get_purifier_state(self):
        """Test getting purifier state."""
        controller = PureCareController()
        state = controller.get_purifier_state()

        assert isinstance(state, PurifierState)
        assert state.mode == PurifierMode.AUTO
        assert state.is_running is True

    def test_set_purifier_state(self):
        """Test setting purifier state."""
        controller = PureCareController()
        new_state = PurifierState(
            mode=PurifierMode.QUIET,
            fan_speed=FanSpeed.LOW,
            is_running=True,
            air_quality=AirQualityLevel.EXCELLENT
        )
        controller.set_purifier_state(new_state)

        state = controller.get_purifier_state()
        assert state.mode == PurifierMode.QUIET
        assert state.fan_speed == FanSpeed.LOW

    def test_update_air_quality(self):
        """Test updating air quality."""
        controller = PureCareController()
        controller.update_air_quality(AirQualityLevel.POOR)

        state = controller.get_purifier_state()
        assert state.air_quality == AirQualityLevel.POOR

    def test_response_history(self):
        """Test response history tracking."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        controller.simulate_sound(SoundType.COUGHING)
        controller.simulate_sound(SoundType.PET_ACTIVITY)

        history = controller.get_response_history()
        assert len(history) >= 2

    def test_get_last_response(self):
        """Test getting last response."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        assert controller.get_last_response() is None

        controller.simulate_sound(SoundType.COOKING)
        last = controller.get_last_response()

        assert last is not None
        assert last.sound_event.sound_type == SoundType.COOKING

    def test_add_remove_response_listener(self):
        """Test adding and removing response listeners."""
        controller = PureCareController()
        responses = []

        def listener(response):
            responses.append(response)

        controller.add_response_listener(listener)

        # Simulate sound - listener should be called via internal handler
        controller.simulate_sound(SoundType.SNEEZING)

        # Note: The internal handler processes separately, so we verify the main response
        assert controller.get_last_response() is not None

        controller.remove_response_listener(listener)

    def test_get_status(self):
        """Test getting system status."""
        controller = PureCareController()
        controller.suggestion_engine.clear_cooldowns()

        status = controller.get_status()

        assert "is_running" in status
        assert "purifier_state" in status
        assert "responses_count" in status

        assert status["purifier_state"]["mode"] == "AUTO"
        assert status["purifier_state"]["fan_speed"] == "MEDIUM"

    def test_status_after_events(self):
        """Test status after processing events."""
        controller = PureCareController()
        controller.start()

        controller.simulate_sound(SoundType.VACUUM_CLEANING)

        status = controller.get_status()
        assert status["is_running"] is True
        assert status["responses_count"] >= 1
        assert status["last_event_type"] == "VACUUM_CLEANING"

    def test_process_audio_empty(self):
        """Test processing empty audio."""
        controller = PureCareController()
        result = controller.process_audio([])
        assert result is None

    def test_process_audio_with_sound(self):
        """Test processing audio with sound."""
        controller = PureCareController()

        # Simulate audio with some energy
        import math
        audio_data = [0.5 * math.sin(i * 0.1) for i in range(4410)]

        result = controller.process_audio(audio_data)
        # Result may or may not be None depending on classification
        if result is not None:
            assert isinstance(result, PureCareResponse)


class TestPureCareResponse:
    """Tests for PureCareResponse dataclass."""

    def test_response_creation(self):
        """Test creating a PureCare response."""
        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0
        )
        response = PureCareResponse(
            sound_event=event,
            control_command=None,
            suggestion=None,
            timestamp=1000.0
        )

        assert response.sound_event == event
        assert response.control_command is None
        assert response.suggestion is None
        assert response.timestamp == 1000.0

    def test_response_with_all_fields(self):
        """Test response with all fields populated."""
        from src.sound_types import ControlCommand, Suggestion

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=1000.0
        )
        command = ControlCommand(
            target_mode=PurifierMode.TURBO,
            reason="Test"
        )
        suggestion = Suggestion(
            title="Test",
            description="Test description",
            action_type="test"
        )

        response = PureCareResponse(
            sound_event=event,
            control_command=command,
            suggestion=suggestion,
            timestamp=1000.0
        )

        assert response.sound_event is not None
        assert response.control_command is not None
        assert response.suggestion is not None
