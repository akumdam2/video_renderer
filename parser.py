"""
JSON parser and validator for chat video scripts.
"""

import json
from typing import Dict, List, Any
from config import DEFAULT_WIDTH, DEFAULT_HEIGHT, DEFAULT_FPS, DEFAULT_HOLD_AT_END


class ValidationError(Exception):
    """Raised when JSON validation fails."""
    pass


def load_script(filepath: str) -> Dict[str, Any]:
    """
    Load and validate a JSON script file.
    
    Args:
        filepath: Path to the JSON script file
        
    Returns:
        Validated script dictionary
        
    Raises:
        ValidationError: If the script is invalid
        FileNotFoundError: If the file doesn't exist
        json.JSONDecodeError: If JSON is malformed
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        script = json.load(f)
    
    validate_script(script)
    return script


def validate_script(script: Dict[str, Any]) -> None:
    """
    Validate script structure and contents.
    
    Args:
        script: The parsed JSON script
        
    Raises:
        ValidationError: If validation fails
    """
    # Check required top-level keys
    required_keys = ['person_a', 'person_b', 'messages']
    for key in required_keys:
        if key not in script:
            raise ValidationError(f"Missing required key: '{key}'")
    
    # Validate person names
    if not isinstance(script['person_a'], str) or not script['person_a']:
        raise ValidationError("'person_a' must be a non-empty string")
    if not isinstance(script['person_b'], str) or not script['person_b']:
        raise ValidationError("'person_b' must be a non-empty string")
    
    # Validate messages array
    if not isinstance(script['messages'], list):
        raise ValidationError("'messages' must be an array")
    if len(script['messages']) == 0:
        raise ValidationError("'messages' array cannot be empty")
    
    # Validate each message
    for i, msg in enumerate(script['messages']):
        if not isinstance(msg, dict):
            raise ValidationError(f"Message {i} must be an object")
        
        # Check required message fields
        if 'sender' not in msg:
            raise ValidationError(f"Message {i} missing 'sender' field")
        if 'text' not in msg:
            raise ValidationError(f"Message {i} missing 'text' field")
        if 'delay_after' not in msg:
            raise ValidationError(f"Message {i} missing 'delay_after' field")
        
        # Validate sender
        if msg['sender'] not in ['a', 'b']:
            raise ValidationError(f"Message {i} 'sender' must be 'a' or 'b', got '{msg['sender']}'")
        
        # Validate text
        if not isinstance(msg['text'], str) or not msg['text']:
            raise ValidationError(f"Message {i} 'text' must be a non-empty string")
        
        # Validate delay_after
        if not isinstance(msg['delay_after'], (int, float)) or msg['delay_after'] < 0:
            raise ValidationError(f"Message {i} 'delay_after' must be a non-negative number")
        
        # Validate optional typing_duration
        if 'typing_duration' in msg:
            if not isinstance(msg['typing_duration'], (int, float)) or msg['typing_duration'] < 0:
                raise ValidationError(f"Message {i} 'typing_duration' must be a non-negative number")
    
    # Validate config if present
    if 'config' in script:
        config = script['config']
        if not isinstance(config, dict):
            raise ValidationError("'config' must be an object")
        
        # Validate config fields if present
        if 'fps' in config:
            if not isinstance(config['fps'], int) or config['fps'] <= 0:
                raise ValidationError("'config.fps' must be a positive integer")
        
        if 'width' in config:
            if not isinstance(config['width'], int) or config['width'] <= 0:
                raise ValidationError("'config.width' must be a positive integer")
        
        if 'height' in config:
            if not isinstance(config['height'], int) or config['height'] <= 0:
                raise ValidationError("'config.height' must be a positive integer")
        
        if 'hold_at_end' in config:
            if not isinstance(config['hold_at_end'], (int, float)) or config['hold_at_end'] < 0:
                raise ValidationError("'config.hold_at_end' must be a non-negative number")
        
        if 'person_a_image' in config:
            if not isinstance(config['person_a_image'], str):
                raise ValidationError("'config.person_a_image' must be a string (file path)")
        
        if 'person_b_image' in config:
            if not isinstance(config['person_b_image'], str):
                raise ValidationError("'config.person_b_image' must be a string (file path)")


def get_config_value(script: Dict[str, Any], key: str, default: Any) -> Any:
    """
    Get a configuration value from the script or return default.
    
    Args:
        script: The parsed script
        key: Config key to retrieve
        default: Default value if not specified
        
    Returns:
        The config value or default
    """
    if 'config' in script and key in script['config']:
        return script['config'][key]
    return default


def get_video_config(script: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract video configuration from script with defaults.
    
    Args:
        script: The parsed script
        
    Returns:
        Dictionary with fps, width, height, hold_at_end
    """
    return {
        'fps': get_config_value(script, 'fps', DEFAULT_FPS),
        'width': get_config_value(script, 'width', DEFAULT_WIDTH),
        'height': get_config_value(script, 'height', DEFAULT_HEIGHT),
        'hold_at_end': get_config_value(script, 'hold_at_end', DEFAULT_HOLD_AT_END),
    }

