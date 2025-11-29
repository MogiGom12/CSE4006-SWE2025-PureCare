"""
PureCare Controller - Main Integration Module.

This module provides the main controller that integrates sound detection,
control generation, and suggestion engine for the Smart Home AI Purifier.
"""

import time
from typing import Callable, List, Optional, Tuple
from dataclasses import dataclass

from .sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    PurifierMode,
    FanSpeed,
    AirQualityLevel,
    ControlCommand,
    Suggestion
)
from .sound_detector import SoundDetector
from .control_generator import ControlGenerator
from .suggestion_engine import SuggestionEngine


@dataclass
class PureCareResponse:
    """
    Response from the PureCare controller.
    """
    sound_event: Optional[SoundEvent]
    control_command: Optional[ControlCommand]
    suggestion: Optional[Suggestion]
    timestamp: float


class PureCareController:
    """
    Main controller for the PureCare Smart Home AI Purifier.
    
    This controller integrates:
    - Sound detection
    - Control command generation
    - User suggestion generation
    
    It provides a unified interface for the smart purifier system.
    """

    def __init__(
        self,
        sound_detector: Optional[SoundDetector] = None,
        control_generator: Optional[ControlGenerator] = None,
        suggestion_engine: Optional[SuggestionEngine] = None
    ):
        """
        Initialize the PureCare controller.

        Args:
            sound_detector: Sound detector instance. Creates default if None.
            control_generator: Control generator instance. Creates default if None.
            suggestion_engine: Suggestion engine instance. Creates default if None.
        """
        self.sound_detector = sound_detector or SoundDetector()
        self.control_generator = control_generator or ControlGenerator()
        self.suggestion_engine = suggestion_engine or SuggestionEngine()

        # Current purifier state
        self._purifier_state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD
        )

        # Event listeners
        self._response_listeners: List[Callable[[PureCareResponse], None]] = []
        self._response_history: List[PureCareResponse] = []

    def process_sound_event(self, sound_event: SoundEvent) -> PureCareResponse:
        """
        Process a sound event and generate response.

        Args:
            sound_event: The detected sound event.

        Returns:
            PureCareResponse with control command and suggestion.
        """
        # Generate control command
        control_command = self.control_generator.generate_control(
            sound_event,
            self._purifier_state
        )

        # Apply control command if generated
        if control_command:
            self._apply_control_command(control_command)

        # Generate suggestion
        suggestion = self.suggestion_engine.generate_suggestion(
            sound_event,
            self._purifier_state
        )

        response = PureCareResponse(
            sound_event=sound_event,
            control_command=control_command,
            suggestion=suggestion,
            timestamp=time.time()
        )

        self._response_history.append(response)
        
        # Notify response listeners
        for listener in self._response_listeners:
            listener(response)
        
        return response

    def _apply_control_command(self, command: ControlCommand) -> None:
        """
        Apply a control command to update purifier state.

        Args:
            command: Control command to apply.
        """
        if command.target_mode is not None:
            self._purifier_state.mode = command.target_mode

        if command.target_fan_speed is not None:
            self._purifier_state.fan_speed = command.target_fan_speed

        if command.turn_on is not None:
            self._purifier_state.is_running = command.turn_on

    def process_audio(self, audio_data: List[float]) -> Optional[PureCareResponse]:
        """
        Process raw audio data and generate response.

        Args:
            audio_data: Raw audio samples.

        Returns:
            PureCareResponse if sound detected, None otherwise.
        """
        sound_event = self.sound_detector.process_audio_sample(audio_data)
        if sound_event:
            return self.process_sound_event(sound_event)
        return None

    def simulate_sound(
        self,
        sound_type: SoundType,
        confidence: float = 0.85
    ) -> PureCareResponse:
        """
        Simulate a sound detection for testing.

        Args:
            sound_type: Type of sound to simulate.
            confidence: Confidence level for the simulated detection.

        Returns:
            PureCareResponse for the simulated sound.
        """
        sound_event = self.sound_detector.simulate_sound_detection(
            sound_type,
            confidence
        )
        return self.process_sound_event(sound_event)

    def add_response_listener(
        self,
        callback: Callable[[PureCareResponse], None]
    ) -> None:
        """
        Add a listener for PureCare responses.

        Args:
            callback: Function to call when a response is generated.
        """
        if callback not in self._response_listeners:
            self._response_listeners.append(callback)

    def remove_response_listener(
        self,
        callback: Callable[[PureCareResponse], None]
    ) -> None:
        """
        Remove a response listener.

        Args:
            callback: Listener function to remove.
        """
        if callback in self._response_listeners:
            self._response_listeners.remove(callback)

    def get_purifier_state(self) -> PurifierState:
        """
        Get the current purifier state.

        Returns:
            Current PurifierState.
        """
        return self._purifier_state

    def set_purifier_state(self, state: PurifierState) -> None:
        """
        Set the purifier state directly.

        Args:
            state: New purifier state.
        """
        self._purifier_state = state

    def update_air_quality(self, quality: AirQualityLevel) -> None:
        """
        Update the current air quality reading.

        Args:
            quality: New air quality level.
        """
        self._purifier_state.air_quality = quality

    def get_response_history(self, limit: int = 10) -> List[PureCareResponse]:
        """
        Get recent response history.

        Args:
            limit: Maximum number of responses to return.

        Returns:
            List of recent PureCareResponses.
        """
        return self._response_history[-limit:]

    def get_last_response(self) -> Optional[PureCareResponse]:
        """
        Get the most recent response.

        Returns:
            Last PureCareResponse or None if no responses yet.
        """
        return self._response_history[-1] if self._response_history else None

    def start(self) -> None:
        """Start the PureCare system."""
        self.sound_detector.start()

    def stop(self) -> None:
        """Stop the PureCare system."""
        self.sound_detector.stop()

    def is_running(self) -> bool:
        """
        Check if the PureCare system is running.

        Returns:
            True if the system is running.
        """
        return self.sound_detector.is_running

    def get_status(self) -> dict:
        """
        Get the current system status.

        Returns:
            Dictionary with system status information.
        """
        return {
            "is_running": self.is_running(),
            "purifier_state": {
                "mode": self._purifier_state.mode.name,
                "fan_speed": self._purifier_state.fan_speed.name,
                "is_running": self._purifier_state.is_running,
                "air_quality": self._purifier_state.air_quality.name,
                "filter_life_percent": self._purifier_state.filter_life_percent
            },
            "responses_count": len(self._response_history),
            "last_event_type": (
                self._response_history[-1].sound_event.sound_type.name
                if self._response_history and self._response_history[-1].sound_event
                else None
            )
        }
