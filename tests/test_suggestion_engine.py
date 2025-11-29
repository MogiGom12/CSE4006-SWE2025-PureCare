"""
Unit tests for Suggestion Engine module.
"""

import pytest
import time
from src.suggestion_engine import (
    SuggestionEngine,
    SuggestionTemplate,
    SuggestionCategory
)
from src.sound_types import (
    SoundType,
    SoundEvent,
    PurifierState,
    PurifierMode,
    FanSpeed,
    AirQualityLevel,
    Suggestion
)


class TestSuggestionEngine:
    """Tests for SuggestionEngine."""

    def test_engine_initialization(self):
        """Test engine initialization with default templates."""
        engine = SuggestionEngine()
        assert len(engine.templates) > 0

    def test_engine_custom_templates(self):
        """Test engine with custom templates."""
        custom_templates = [
            SuggestionTemplate(
                sound_type=SoundType.COUGHING,
                title="Custom Health Alert",
                description="Custom description",
                action_type="custom_action",
                category=SuggestionCategory.HEALTH,
                priority=10
            )
        ]
        engine = SuggestionEngine(templates=custom_templates)
        assert len(engine.templates) == 1

    def test_generate_suggestion_for_coughing(self):
        """Test suggestion generation for coughing."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)

        assert suggestion is not None
        assert "Health" in suggestion.title or "Coughing" in suggestion.title
        assert suggestion.action_type == "health_check"
        assert suggestion.sound_event == event

    def test_generate_suggestion_for_sneezing(self):
        """Test suggestion generation for sneezing."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.SNEEZING,
            confidence=0.8,
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)

        assert suggestion is not None
        assert "Allergy" in suggestion.title or "Sneezing" in suggestion.title

    def test_generate_suggestion_for_pet_activity(self):
        """Test suggestion generation for pet activity."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.PET_ACTIVITY,
            confidence=0.75,
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)

        assert suggestion is not None
        assert "Pet" in suggestion.title

    def test_generate_suggestion_for_baby_crying(self):
        """Test suggestion generation for baby crying."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.BABY_CRYING,
            confidence=0.85,
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)

        assert suggestion is not None
        assert "Baby" in suggestion.title
        assert suggestion.priority == 10

    def test_no_suggestion_for_unknown_sound(self):
        """Test no suggestion for unknown sound."""
        engine = SuggestionEngine()
        event = SoundEvent(
            sound_type=SoundType.UNKNOWN,
            confidence=0.9,
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)
        assert suggestion is None

    def test_no_suggestion_for_low_confidence(self):
        """Test no suggestion for low confidence."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.3,  # Below threshold
            timestamp=time.time()
        )
        suggestion = engine.generate_suggestion(event)
        assert suggestion is None

    def test_suggestion_cooldown(self):
        """Test suggestion cooldown prevents rapid repeats."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        current_time = time.time()

        # First suggestion should work
        event1 = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=current_time
        )
        suggestion1 = engine.generate_suggestion(event1)
        assert suggestion1 is not None

        # Second suggestion immediately should be blocked by cooldown
        event2 = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=current_time + 1  # Only 1 second later
        )
        suggestion2 = engine.generate_suggestion(event2)
        assert suggestion2 is None

    def test_personalize_with_poor_air_quality(self):
        """Test suggestion personalization with poor air quality."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=time.time()
        )
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.POOR
        )
        suggestion = engine.generate_suggestion(event, state)

        assert suggestion is not None
        assert "poor" in suggestion.description.lower()

    def test_personalize_with_low_filter(self):
        """Test suggestion personalization with low filter life."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=time.time()
        )
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD,
            filter_life_percent=15.0
        )
        suggestion = engine.generate_suggestion(event, state)

        assert suggestion is not None
        assert "filter" in suggestion.description.lower()

    def test_get_multiple_suggestions(self):
        """Test getting multiple suggestions."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        current_time = time.time()
        events = [
            SoundEvent(
                sound_type=SoundType.COUGHING,
                confidence=0.85,
                timestamp=current_time
            ),
            SoundEvent(
                sound_type=SoundType.PET_ACTIVITY,
                confidence=0.75,
                timestamp=current_time
            ),
            SoundEvent(
                sound_type=SoundType.COOKING,
                confidence=0.7,
                timestamp=current_time
            )
        ]
        suggestions = engine.get_multiple_suggestions(events, max_suggestions=2)

        assert len(suggestions) <= 2
        # Should be sorted by priority
        if len(suggestions) > 1:
            assert suggestions[0].priority >= suggestions[1].priority

    def test_maintenance_suggestion_critical(self):
        """Test maintenance suggestion for critical filter."""
        engine = SuggestionEngine()
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD,
            filter_life_percent=5.0
        )
        suggestion = engine.get_maintenance_suggestion(state)

        assert suggestion is not None
        assert "Urgent" in suggestion.title
        assert suggestion.action_type == "filter_replace"
        assert suggestion.priority == 10

    def test_maintenance_suggestion_warning(self):
        """Test maintenance suggestion for low filter."""
        engine = SuggestionEngine()
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD,
            filter_life_percent=15.0
        )
        suggestion = engine.get_maintenance_suggestion(state)

        assert suggestion is not None
        assert "Reminder" in suggestion.title
        assert suggestion.action_type == "filter_order"

    def test_no_maintenance_suggestion_healthy_filter(self):
        """Test no maintenance suggestion for healthy filter."""
        engine = SuggestionEngine()
        state = PurifierState(
            mode=PurifierMode.AUTO,
            fan_speed=FanSpeed.MEDIUM,
            is_running=True,
            air_quality=AirQualityLevel.GOOD,
            filter_life_percent=80.0
        )
        suggestion = engine.get_maintenance_suggestion(state)
        assert suggestion is None

    def test_suggestion_history(self):
        """Test suggestion history tracking."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=time.time()
        )
        engine.generate_suggestion(event)

        history = engine.get_suggestion_history()
        assert len(history) >= 1

    def test_add_template(self):
        """Test adding a custom template."""
        engine = SuggestionEngine()
        new_template = SuggestionTemplate(
            sound_type=SoundType.UNKNOWN,
            title="Custom Unknown Alert",
            description="Custom description",
            action_type="custom_action",
            category=SuggestionCategory.COMFORT,
            priority=1
        )
        engine.add_template(new_template)

        # Now UNKNOWN should have a template
        assert SoundType.UNKNOWN in engine.templates

    def test_remove_template(self):
        """Test removing a template."""
        engine = SuggestionEngine()
        removed = engine.remove_template(SoundType.COUGHING)
        assert removed is not None
        assert SoundType.COUGHING not in engine.templates

    def test_clear_cooldowns(self):
        """Test clearing cooldowns."""
        engine = SuggestionEngine()
        engine.clear_cooldowns()

        event = SoundEvent(
            sound_type=SoundType.COUGHING,
            confidence=0.85,
            timestamp=time.time()
        )
        suggestion1 = engine.generate_suggestion(event)
        assert suggestion1 is not None

        # Clear cooldowns
        engine.clear_cooldowns()

        # Same event should now work again
        suggestion2 = engine.generate_suggestion(event)
        assert suggestion2 is not None
