"""
Control Generator Module for Smart Home AI Purifier.

This module generates control commands for the air purifier
based on detected sounds and current purifier state.
"""

from typing import Optional, List
from dataclasses import dataclass

from .sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    PurifierMode,
    FanSpeed,
    AirQualityLevel,
    ControlCommand
)


@dataclass
class ControlRule:
    """
    Defines a control rule for responding to sound events.
    """
    sound_type: SoundType
    target_mode: Optional[PurifierMode]
    target_fan_speed: Optional[FanSpeed]
    min_confidence: float
    priority: int
    reason_template: str


class ControlGenerator:
    """
    Generates control commands for the air purifier based on sound events.
    
    This class implements the logic to determine appropriate purifier
    settings in response to different detected sounds.
    """

    # Default control rules for different sound types
    DEFAULT_RULES: List[ControlRule] = [
        ControlRule(
            sound_type=SoundType.COUGHING,
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.HIGH,
            min_confidence=0.7,
            priority=8,
            reason_template="Coughing detected - increasing purification to improve air quality"
        ),
        ControlRule(
            sound_type=SoundType.SNEEZING,
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.HIGH,
            min_confidence=0.7,
            priority=8,
            reason_template="Sneezing detected - activating turbo mode for allergen removal"
        ),
        ControlRule(
            sound_type=SoundType.PET_ACTIVITY,
            target_mode=PurifierMode.PET_MODE,
            target_fan_speed=FanSpeed.MEDIUM,
            min_confidence=0.6,
            priority=5,
            reason_template="Pet activity detected - switching to pet mode for dander removal"
        ),
        ControlRule(
            sound_type=SoundType.COOKING,
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.HIGH,
            min_confidence=0.6,
            priority=7,
            reason_template="Cooking activity detected - increasing ventilation for odor removal"
        ),
        ControlRule(
            sound_type=SoundType.VACUUM_CLEANING,
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.TURBO,
            min_confidence=0.7,
            priority=9,
            reason_template="Vacuum cleaning detected - maximum purification for dust particles"
        ),
        ControlRule(
            sound_type=SoundType.BABY_CRYING,
            target_mode=PurifierMode.BABY_MODE,
            target_fan_speed=FanSpeed.LOW,
            min_confidence=0.7,
            priority=10,
            reason_template="Baby detected - switching to quiet baby mode"
        ),
        ControlRule(
            sound_type=SoundType.HEAVY_TRAFFIC,
            target_mode=PurifierMode.NORMAL,
            target_fan_speed=FanSpeed.MEDIUM,
            min_confidence=0.5,
            priority=4,
            reason_template="Traffic noise detected - maintaining air quality from outside pollution"
        ),
        ControlRule(
            sound_type=SoundType.SMOKING_DETECTED,
            target_mode=PurifierMode.TURBO,
            target_fan_speed=FanSpeed.TURBO,
            min_confidence=0.8,
            priority=10,
            reason_template="Smoke detected - maximum purification for smoke particles"
        ),
        ControlRule(
            sound_type=SoundType.WINDOW_OPEN,
            target_mode=PurifierMode.NORMAL,
            target_fan_speed=FanSpeed.MEDIUM,
            min_confidence=0.6,
            priority=3,
            reason_template="Window may be open - adjusting for outside air"
        ),
        ControlRule(
            sound_type=SoundType.AIR_CONDITIONER,
            target_mode=PurifierMode.AUTO,
            target_fan_speed=None,
            min_confidence=0.6,
            priority=2,
            reason_template="AC running - switching to auto mode for optimal coordination"
        ),
        ControlRule(
            sound_type=SoundType.SILENCE,
            target_mode=PurifierMode.QUIET,
            target_fan_speed=FanSpeed.LOW,
            min_confidence=0.9,
            priority=1,
            reason_template="Quiet environment - reducing to quiet mode"
        ),
    ]

    def __init__(self, rules: Optional[List[ControlRule]] = None):
        """
        Initialize the control generator.

        Args:
            rules: Custom control rules. Uses default rules if None.
        """
        self.rules = {rule.sound_type: rule for rule in (rules or self.DEFAULT_RULES)}

    def generate_control(
        self,
        sound_event: SoundEvent,
        current_state: Optional[PurifierState] = None
    ) -> Optional[ControlCommand]:
        """
        Generate a control command based on a sound event.

        Args:
            sound_event: The detected sound event.
            current_state: Current purifier state (optional).

        Returns:
            ControlCommand if action needed, None otherwise.
        """
        if sound_event.sound_type == SoundType.UNKNOWN:
            return None

        rule = self.rules.get(sound_event.sound_type)
        if not rule:
            return None

        # Check confidence threshold
        if sound_event.confidence < rule.min_confidence:
            return None

        # Check if state change is needed
        if current_state and self._is_already_optimal(current_state, rule):
            return None

        # Generate the control command
        return ControlCommand(
            target_mode=rule.target_mode,
            target_fan_speed=rule.target_fan_speed,
            turn_on=True,
            reason=rule.reason_template,
            priority=rule.priority
        )

    def _is_already_optimal(self, state: PurifierState, rule: ControlRule) -> bool:
        """
        Check if the current state is already optimal for the rule.

        Args:
            state: Current purifier state.
            rule: Control rule to check against.

        Returns:
            True if no state change is needed.
        """
        if not state.is_running:
            return False

        mode_match = rule.target_mode is None or state.mode == rule.target_mode
        speed_match = rule.target_fan_speed is None or state.fan_speed == rule.target_fan_speed

        return mode_match and speed_match

    def prioritize_commands(self, commands: List[ControlCommand]) -> Optional[ControlCommand]:
        """
        Select the highest priority command from a list.

        Args:
            commands: List of control commands to prioritize.

        Returns:
            The highest priority command, or None if list is empty.
        """
        if not commands:
            return None

        return max(commands, key=lambda c: c.priority)

    def add_rule(self, rule: ControlRule) -> None:
        """
        Add or update a control rule.

        Args:
            rule: Control rule to add.
        """
        self.rules[rule.sound_type] = rule

    def remove_rule(self, sound_type: SoundType) -> Optional[ControlRule]:
        """
        Remove a control rule.

        Args:
            sound_type: Sound type whose rule should be removed.

        Returns:
            The removed rule, or None if not found.
        """
        return self.rules.pop(sound_type, None)

    def get_rule(self, sound_type: SoundType) -> Optional[ControlRule]:
        """
        Get a control rule for a sound type.

        Args:
            sound_type: Sound type to look up.

        Returns:
            The control rule, or None if not found.
        """
        return self.rules.get(sound_type)
