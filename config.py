"""
Configuration constants for the chat video generator.
Defines UI layout, colors, and styling parameters.
"""

# Video settings
DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 1920
DEFAULT_FPS = 30
DEFAULT_HOLD_AT_END = 2.0

# Colors (RGB tuples)
COLOR_BACKGROUND = (255, 255, 255)  # White
COLOR_HEADER_BG = (245, 245, 245)  # Light gray
COLOR_HEADER_TEXT = (0, 0, 0)  # Black
COLOR_PERSON_A_BUBBLE = (0, 122, 255)  # Blue (iMessage-style)
COLOR_PERSON_B_BUBBLE = (230, 230, 230)  # Gray
COLOR_PERSON_A_TEXT = (255, 255, 255)  # White text on blue
COLOR_PERSON_B_TEXT = (0, 0, 0)  # Black text on gray

# Layout measurements (pixels)
HEADER_HEIGHT = 100
HEADER_FONT_SIZE = 40
MESSAGE_FONT_SIZE = 36
BUBBLE_PADDING_X = 30
BUBBLE_PADDING_Y = 20
BUBBLE_MARGIN_X = 40  # Margin from screen edge
BUBBLE_MARGIN_Y = 20  # Vertical spacing between bubbles
BUBBLE_RADIUS = 25  # Corner radius for rounded rectangles
BUBBLE_MAX_WIDTH = 700  # Maximum bubble width
MESSAGE_AREA_TOP = HEADER_HEIGHT + 40  # Start of message area

# Profile picture settings
AVATAR_SIZE = 50  # Diameter of circular avatar
AVATAR_MARGIN = 15  # Space between avatar and bubble

# Typing bubble settings
TYPING_BUBBLE_WIDTH = 80
TYPING_BUBBLE_HEIGHT = 50
TYPING_DOT_SIZE = 8
TYPING_DOT_SPACING = 12
