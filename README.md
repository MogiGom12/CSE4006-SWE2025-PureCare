# CSE4006-SWE2025-PureCare

## Smart Home AI Purifier with Sound Detection

PureCare is an intelligent air purifier control system developed for LG Electronics that uses sound detection to automatically adjust purifier settings and provide user suggestions for optimal indoor air quality.

## Features

### Sound Detection
- **Respiratory Sounds**: Detects coughing and sneezing to activate turbo mode for allergen removal
- **Pet Activity**: Recognizes pet sounds to switch to pet mode for dander removal
- **Household Activities**: Identifies cooking, vacuum cleaning, and other activities
- **Baby Detection**: Detects baby crying to switch to quiet baby mode
- **Environmental Sounds**: Monitors traffic noise and window/door sounds

### Automatic Control
- Intelligent mode switching based on detected sounds
- Priority-based command system for handling multiple sound events
- State-aware control to avoid unnecessary changes
- Configurable control rules for customization

### User Suggestions
- Health alerts for respiratory concerns
- Allergy notifications with actionable advice
- Energy-saving recommendations
- Filter maintenance reminders
- Context-aware personalized suggestions

## Project Structure

```
├── src/
│   ├── __init__.py           # Package initialization
│   ├── sound_types.py        # Data types and enumerations
│   ├── sound_detector.py     # Audio processing and classification
│   ├── control_generator.py  # Purifier control command generation
│   ├── suggestion_engine.py  # User suggestion generation
│   └── purecare_controller.py # Main controller integration
├── tests/
│   ├── test_sound_types.py
│   ├── test_sound_detector.py
│   ├── test_control_generator.py
│   ├── test_suggestion_engine.py
│   └── test_purecare_controller.py
├── pyproject.toml            # Project configuration
└── README.md
```

## Installation

```bash
# Clone the repository
git clone https://github.com/MogiGom12/CSE4006-SWE2025-PureCare.git
cd CSE4006-SWE2025-PureCare

# Install the package
pip install -e .

# Install development dependencies
pip install -e ".[dev]"
```

## Usage

### Basic Usage

```python
from src.purecare_controller import PureCareController
from src.sound_types import SoundType

# Create the controller
controller = PureCareController()

# Start the system
controller.start()

# Simulate sound detection (for testing)
response = controller.simulate_sound(SoundType.COUGHING, confidence=0.85)

# Check the response
print(f"Detected: {response.sound_event.sound_type.name}")
print(f"Action: {response.control_command.target_mode.name if response.control_command else 'None'}")
print(f"Suggestion: {response.suggestion.title if response.suggestion else 'None'}")

# Get current status
status = controller.get_status()
print(f"Purifier Mode: {status['purifier_state']['mode']}")
```

### Processing Audio Data

```python
# Process real audio samples
audio_samples = [...]  # Your audio data
response = controller.process_audio(audio_samples)
```

### Custom Control Rules

```python
from src.control_generator import ControlGenerator, ControlRule
from src.sound_types import SoundType, PurifierMode, FanSpeed

# Create custom rule
custom_rule = ControlRule(
    sound_type=SoundType.COOKING,
    target_mode=PurifierMode.TURBO,
    target_fan_speed=FanSpeed.TURBO,
    min_confidence=0.5,
    priority=10,
    reason_template="Custom cooking detection"
)

# Add to generator
generator = ControlGenerator()
generator.add_rule(custom_rule)
```

## Supported Sound Types

| Sound Type | Purifier Action | Priority |
|------------|-----------------|----------|
| Coughing | Turbo Mode, High Fan | 8 |
| Sneezing | Turbo Mode, High Fan | 8 |
| Pet Activity | Pet Mode, Medium Fan | 5 |
| Cooking | Turbo Mode, High Fan | 7 |
| Vacuum Cleaning | Turbo Mode, Turbo Fan | 9 |
| Baby Crying | Baby Mode, Low Fan | 10 |
| Heavy Traffic | Normal Mode, Medium Fan | 4 |
| Smoking Detected | Turbo Mode, Turbo Fan | 10 |
| Silence | Quiet Mode, Low Fan | 1 |

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_sound_detector.py
```

## Architecture

The system follows a modular architecture:

1. **SoundDetector**: Captures and classifies audio input
2. **ControlGenerator**: Generates control commands based on sound events
3. **SuggestionEngine**: Creates user-facing suggestions
4. **PureCareController**: Integrates all components

```
Audio Input → SoundDetector → SoundEvent
                    ↓
              ControlGenerator → ControlCommand → Purifier
                    ↓
              SuggestionEngine → Suggestion → User
```

## License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## Course Information

- **Course**: CSE4006 Software Engineering
- **Year**: 2025
- **Project**: LG Electronics Smart Home AI Purifier