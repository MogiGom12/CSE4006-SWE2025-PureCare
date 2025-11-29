"""
Suggestion Engine for Smart Home AI Purifier.

This module provides intelligent suggestions to users based on
detected sounds and environmental conditions.
"""

from typing import List, Optional, Dict
from dataclasses import dataclass
from enum import Enum, auto

from .sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    AirQualityLevel,
    Suggestion
)


class SuggestionCategory(Enum):
    """Categories of suggestions."""
    HEALTH = auto()
    COMFORT = auto()
    ENERGY_SAVING = auto()
    MAINTENANCE = auto()
    SAFETY = auto()


@dataclass
class SuggestionTemplate:
    """Template for generating suggestions."""
    sound_type: SoundType
    title: str
    description: str
    action_type: str
    category: SuggestionCategory
    priority: int
    min_confidence: float = 0.6
    cooldown_seconds: float = 300.0  # Don't repeat same suggestion for 5 minutes


class SuggestionEngine:
    """
    Generates intelligent suggestions for users based on detected sounds.
    
    This engine provides personalized recommendations to help users
    improve their indoor air quality and health.
    """

    # Default suggestion templates
    DEFAULT_TEMPLATES: List[SuggestionTemplate] = [
        SuggestionTemplate(
            sound_type=SoundType.COUGHING,
            title="Health Alert: Persistent Coughing Detected",
            description=(
                "We've detected coughing in your home. This could indicate "
                "respiratory irritation from allergens or dry air. "
                "Consider checking the humidity level and ensuring your "
                "filter is clean for optimal air quality."
            ),
            action_type="health_check",
            category=SuggestionCategory.HEALTH,
            priority=8
        ),
        SuggestionTemplate(
            sound_type=SoundType.SNEEZING,
            title="Allergy Alert: Sneezing Detected",
            description=(
                "Sneezing has been detected. This may indicate allergens "
                "in the air such as pollen, dust, or pet dander. "
                "The purifier is now in turbo mode. Consider keeping "
                "windows closed and vacuuming with a HEPA filter."
            ),
            action_type="allergy_alert",
            category=SuggestionCategory.HEALTH,
            priority=8
        ),
        SuggestionTemplate(
            sound_type=SoundType.PET_ACTIVITY,
            title="Pet Mode Activated",
            description=(
                "Pet activity detected! The purifier has switched to pet mode "
                "to better capture pet dander and hair. For best results, "
                "groom your pet regularly and consider running the purifier "
                "continuously in rooms where pets spend the most time."
            ),
            action_type="pet_care",
            category=SuggestionCategory.COMFORT,
            priority=5
        ),
        SuggestionTemplate(
            sound_type=SoundType.COOKING,
            title="Cooking Mode: Enhanced Ventilation",
            description=(
                "Cooking activity detected. The purifier is increasing "
                "its speed to remove cooking odors and particles. "
                "Tip: Using a range hood along with the purifier provides "
                "the best protection against cooking pollutants."
            ),
            action_type="cooking_mode",
            category=SuggestionCategory.COMFORT,
            priority=6
        ),
        SuggestionTemplate(
            sound_type=SoundType.VACUUM_CLEANING,
            title="Cleaning Mode: Maximum Dust Capture",
            description=(
                "Vacuum cleaning detected! The purifier is now at maximum "
                "power to capture stirred-up dust and particles. "
                "Consider keeping windows closed while cleaning and "
                "running the purifier for 30 minutes after finishing."
            ),
            action_type="cleaning_mode",
            category=SuggestionCategory.COMFORT,
            priority=7
        ),
        SuggestionTemplate(
            sound_type=SoundType.BABY_CRYING,
            title="Baby Mode: Quiet Operation",
            description=(
                "Baby detected in the room. The purifier has switched to "
                "ultra-quiet baby mode to maintain clean air without "
                "disturbing sleep. Ensuring clean air is especially "
                "important for infants' developing respiratory systems."
            ),
            action_type="baby_mode",
            category=SuggestionCategory.HEALTH,
            priority=10
        ),
        SuggestionTemplate(
            sound_type=SoundType.HEAVY_TRAFFIC,
            title="Outside Pollution Alert",
            description=(
                "Traffic noise detected, indicating potential outdoor "
                "pollution. Keep windows closed and let the purifier "
                "filter the indoor air. Air quality typically improves "
                "indoors within 20-30 minutes of running the purifier."
            ),
            action_type="pollution_alert",
            category=SuggestionCategory.HEALTH,
            priority=5
        ),
        SuggestionTemplate(
            sound_type=SoundType.SMOKING_DETECTED,
            title="Safety Alert: Smoke Detected",
            description=(
                "Smoke or smoking activity has been detected. The purifier "
                "is running at maximum capacity. Tobacco smoke contains "
                "harmful particles - please ensure proper ventilation and "
                "avoid smoking indoors for best air quality."
            ),
            action_type="smoke_alert",
            category=SuggestionCategory.SAFETY,
            priority=10
        ),
        SuggestionTemplate(
            sound_type=SoundType.WINDOW_OPEN,
            title="Fresh Air Detected",
            description=(
                "It appears a window may be open. While fresh air is great, "
                "the purifier is working to filter any outdoor pollutants "
                "that may enter. Check outdoor air quality before opening "
                "windows on high pollution days."
            ),
            action_type="window_alert",
            category=SuggestionCategory.COMFORT,
            priority=3
        ),
        SuggestionTemplate(
            sound_type=SoundType.SILENCE,
            title="Energy Saving: Quiet Mode",
            description=(
                "The environment is quiet. The purifier has switched to "
                "quiet mode to save energy while maintaining clean air. "
                "This mode is ideal for sleeping or focused work."
            ),
            action_type="energy_saving",
            category=SuggestionCategory.ENERGY_SAVING,
            priority=1
        ),
    ]

    def __init__(self, templates: Optional[List[SuggestionTemplate]] = None):
        """
        Initialize the suggestion engine.

        Args:
            templates: Custom suggestion templates. Uses defaults if None.
        """
        self.templates: Dict[SoundType, SuggestionTemplate] = {
            t.sound_type: t for t in (templates or self.DEFAULT_TEMPLATES)
        }
        self._last_suggestions: Dict[SoundType, float] = {}
        self._suggestion_history: List[Suggestion] = []

    def generate_suggestion(
        self,
        sound_event: SoundEvent,
        current_state: Optional[PurifierState] = None
    ) -> Optional[Suggestion]:
        """
        Generate a suggestion based on a sound event.

        Args:
            sound_event: The detected sound event.
            current_state: Current purifier state (optional).

        Returns:
            Suggestion if one should be shown, None otherwise.
        """
        if sound_event.sound_type == SoundType.UNKNOWN:
            return None

        template = self.templates.get(sound_event.sound_type)
        if not template:
            return None

        # Check confidence threshold
        if sound_event.confidence < template.min_confidence:
            return None

        # Check cooldown
        last_time = self._last_suggestions.get(sound_event.sound_type, 0)
        if sound_event.timestamp - last_time < template.cooldown_seconds:
            return None

        # Generate the suggestion
        suggestion = Suggestion(
            title=template.title,
            description=self._personalize_description(
                template.description,
                sound_event,
                current_state
            ),
            action_type=template.action_type,
            priority=template.priority,
            sound_event=sound_event
        )

        # Update tracking
        self._last_suggestions[sound_event.sound_type] = sound_event.timestamp
        self._suggestion_history.append(suggestion)

        return suggestion

    def _personalize_description(
        self,
        description: str,
        sound_event: SoundEvent,
        state: Optional[PurifierState]
    ) -> str:
        """
        Personalize suggestion description with context.

        Args:
            description: Base description template.
            sound_event: The triggering sound event.
            state: Current purifier state.

        Returns:
            Personalized description string.
        """
        personalized = description

        # Add air quality context if available
        if state and state.air_quality == AirQualityLevel.POOR:
            personalized += (
                " Note: Current air quality is poor. "
                "Consider running the purifier longer."
            )
        elif state and state.air_quality == AirQualityLevel.HAZARDOUS:
            personalized += (
                " Warning: Air quality is hazardous. "
                "Please take immediate action to improve ventilation."
            )

        # Add filter maintenance reminder if needed
        if state and state.filter_life_percent < 20:
            personalized += (
                f" Reminder: Your filter is at {state.filter_life_percent:.0f}% life. "
                "Consider replacing it soon for optimal performance."
            )

        return personalized

    def get_multiple_suggestions(
        self,
        sound_events: List[SoundEvent],
        current_state: Optional[PurifierState] = None,
        max_suggestions: int = 3
    ) -> List[Suggestion]:
        """
        Generate suggestions for multiple sound events.

        Args:
            sound_events: List of detected sound events.
            current_state: Current purifier state.
            max_suggestions: Maximum number of suggestions to return.

        Returns:
            List of suggestions, prioritized and limited.
        """
        suggestions = []

        for event in sound_events:
            suggestion = self.generate_suggestion(event, current_state)
            if suggestion:
                suggestions.append(suggestion)

        # Sort by priority (highest first) and limit
        suggestions.sort(key=lambda s: s.priority, reverse=True)
        return suggestions[:max_suggestions]

    def get_maintenance_suggestion(
        self,
        state: PurifierState
    ) -> Optional[Suggestion]:
        """
        Generate maintenance-related suggestions.

        Args:
            state: Current purifier state.

        Returns:
            Maintenance suggestion if needed, None otherwise.
        """
        if state.filter_life_percent < 10:
            return Suggestion(
                title="Urgent: Filter Replacement Required",
                description=(
                    f"Your filter is at {state.filter_life_percent:.0f}% life "
                    "and needs immediate replacement. Running the purifier "
                    "with a depleted filter reduces effectiveness and may "
                    "release trapped particles back into the air."
                ),
                action_type="filter_replace",
                priority=10
            )
        elif state.filter_life_percent < 20:
            return Suggestion(
                title="Filter Replacement Reminder",
                description=(
                    f"Your filter is at {state.filter_life_percent:.0f}% life. "
                    "Please order a replacement filter soon to ensure "
                    "continuous clean air protection."
                ),
                action_type="filter_order",
                priority=7
            )

        return None

    def get_suggestion_history(self, limit: int = 10) -> List[Suggestion]:
        """
        Get recent suggestion history.

        Args:
            limit: Maximum number of suggestions to return.

        Returns:
            List of recent suggestions.
        """
        return self._suggestion_history[-limit:]

    def clear_cooldowns(self) -> None:
        """Clear all suggestion cooldowns."""
        self._last_suggestions.clear()

    def add_template(self, template: SuggestionTemplate) -> None:
        """
        Add or update a suggestion template.

        Args:
            template: Template to add.
        """
        self.templates[template.sound_type] = template

    def remove_template(self, sound_type: SoundType) -> Optional[SuggestionTemplate]:
        """
        Remove a suggestion template.

        Args:
            sound_type: Sound type whose template should be removed.

        Returns:
            The removed template, or None if not found.
        """
        return self.templates.pop(sound_type, None)
