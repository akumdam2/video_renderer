"""
PIL-based frame renderer for chat UI.
"""

from PIL import Image, ImageDraw, ImageFont, ImageOps
from typing import Dict, List, Any, Tuple, Optional
import config
import os


class Renderer:
    """
    Renders individual frames of the chat video.
    """
    
    def __init__(self, width: int, height: int, person_a: str, person_b: str,
                 person_a_image: Optional[str] = None, person_b_image: Optional[str] = None):
        """
        Initialize the renderer.
        
        Args:
            width: Frame width in pixels
            height: Frame height in pixels
            person_a: Name of person A
            person_b: Name of person B
            person_a_image: Optional path to person A's profile picture
            person_b_image: Optional path to person B's profile picture
        """
        self.width = width
        self.height = height
        self.person_a = person_a
        self.person_b = person_b
        
        # Load fonts (use default if unavailable)
        try:
            self.header_font = ImageFont.truetype("arial.ttf", config.HEADER_FONT_SIZE)
        except:
            self.header_font = ImageFont.load_default()
        
        try:
            self.message_font = ImageFont.truetype("arial.ttf", config.MESSAGE_FONT_SIZE)
        except:
            self.message_font = ImageFont.load_default()
        
        # Load profile pictures
        self.avatar_a = self._load_avatar(person_a_image)
        self.avatar_b = self._load_avatar(person_b_image)
    
    def _load_avatar(self, image_path: Optional[str]) -> Optional[Image.Image]:
        """
        Load and prepare a circular avatar image.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Circular avatar image or None
        """
        if not image_path or not os.path.exists(image_path):
            return None
        
        try:
            # Load and resize image
            img = Image.open(image_path).convert('RGB')
            img = img.resize((config.AVATAR_SIZE, config.AVATAR_SIZE), Image.Resampling.LANCZOS)
            
            # Create circular mask
            mask = Image.new('L', (config.AVATAR_SIZE, config.AVATAR_SIZE), 0)
            mask_draw = ImageDraw.Draw(mask)
            mask_draw.ellipse((0, 0, config.AVATAR_SIZE, config.AVATAR_SIZE), fill=255)
            
            # Apply mask to create circular image
            output = Image.new('RGBA', (config.AVATAR_SIZE, config.AVATAR_SIZE), (0, 0, 0, 0))
            output.paste(img, (0, 0))
            output.putalpha(mask)
            
            return output
        except Exception as e:
            print(f"Warning: Could not load avatar {image_path}: {e}")
            return None
    
    def render_frame(self, visible_messages: List[Tuple[int, Dict[str, Any]]], 
                     typing_indicator: Optional[Tuple[int, str]] = None) -> Image.Image:
        """
        Render a single frame with the specified visible messages.
        
        Args:
            visible_messages: List of (index, message) tuples to display
            typing_indicator: Optional tuple of (index, sender) for typing indicator
            
        Returns:
            PIL Image object
        """
        # Create blank canvas
        img = Image.new('RGB', (self.width, self.height), config.COLOR_BACKGROUND)
        draw = ImageDraw.Draw(img)
        
        # Draw header
        self._draw_header(draw)
        
        # Draw messages
        current_y = self._draw_messages(draw, img, visible_messages)
        
        # Draw typing indicator if present
        if typing_indicator:
            self._draw_typing_bubble(draw, img, typing_indicator[1], current_y)
        
        return img
    
    def _draw_header(self, draw: ImageDraw.Draw) -> None:
        """
        Draw the header bar.
        
        Args:
            draw: ImageDraw object
        """
        # Draw header background
        draw.rectangle(
            [(0, 0), (self.width, config.HEADER_HEIGHT)],
            fill=config.COLOR_HEADER_BG
        )
        
        # Draw header text (names)
        header_text = f"{self.person_a} & {self.person_b}"
        
        # Get text bounding box for centering
        bbox = draw.textbbox((0, 0), header_text, font=self.header_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Center text in header
        x = (self.width - text_width) // 2
        y = (config.HEADER_HEIGHT - text_height) // 2
        
        draw.text((x, y), header_text, fill=config.COLOR_HEADER_TEXT, font=self.header_font)
    
    def _draw_messages(self, draw: ImageDraw.Draw, img: Image.Image, 
                       visible_messages: List[Tuple[int, Dict[str, Any]]]) -> int:
        """
        Draw all visible message bubbles.
        
        Args:
            draw: ImageDraw object
            img: PIL Image to paste avatars onto
            visible_messages: List of (index, message) tuples
            
        Returns:
            Y position after last message
        """
        current_y = config.MESSAGE_AREA_TOP
        
        for idx, msg in visible_messages:
            sender = msg['sender']
            text = msg['text']
            
            # Determine alignment and colors
            is_person_a = (sender == 'a')
            bubble_color = config.COLOR_PERSON_A_BUBBLE if is_person_a else config.COLOR_PERSON_B_BUBBLE
            text_color = config.COLOR_PERSON_A_TEXT if is_person_a else config.COLOR_PERSON_B_TEXT
            
            # Wrap text and calculate bubble dimensions
            wrapped_lines = self._wrap_text(text, config.BUBBLE_MAX_WIDTH - 2 * config.BUBBLE_PADDING_X)
            
            # Calculate text dimensions
            line_height = self._get_line_height()
            text_height = len(wrapped_lines) * line_height
            bubble_width = min(
                config.BUBBLE_MAX_WIDTH,
                max([self._get_text_width(line) for line in wrapped_lines]) + 2 * config.BUBBLE_PADDING_X
            )
            bubble_height = text_height + 2 * config.BUBBLE_PADDING_Y
            
            # Calculate bubble position (account for avatar space)
            avatar_offset = config.AVATAR_SIZE + config.AVATAR_MARGIN if (is_person_a and self.avatar_a) or (not is_person_a and self.avatar_b) else 0
            
            if is_person_a:
                # Right-aligned
                bubble_x = self.width - config.BUBBLE_MARGIN_X - bubble_width - avatar_offset
                avatar_x = self.width - config.BUBBLE_MARGIN_X - config.AVATAR_SIZE
            else:
                # Left-aligned
                bubble_x = config.BUBBLE_MARGIN_X + avatar_offset
                avatar_x = config.BUBBLE_MARGIN_X
            
            bubble_y = current_y
            
            # Draw avatar if available
            avatar = self.avatar_a if is_person_a else self.avatar_b
            if avatar:
                avatar_y = bubble_y
                img.paste(avatar, (avatar_x, avatar_y), avatar)
            
            # Draw rounded rectangle bubble
            self._draw_rounded_rectangle(
                draw,
                [(bubble_x, bubble_y), (bubble_x + bubble_width, bubble_y + bubble_height)],
                config.BUBBLE_RADIUS,
                fill=bubble_color
            )
            
            # Draw text lines
            text_y = bubble_y + config.BUBBLE_PADDING_Y
            for line in wrapped_lines:
                text_x = bubble_x + config.BUBBLE_PADDING_X
                draw.text((text_x, text_y), line, fill=text_color, font=self.message_font)
                text_y += line_height
            
            # Move to next message position
            current_y += bubble_height + config.BUBBLE_MARGIN_Y
        
        return current_y
    
    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        """
        Wrap text to fit within max_width.
        
        Args:
            text: Text to wrap
            max_width: Maximum width in pixels
            
        Returns:
            List of text lines
        """
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if self._get_text_width(test_line) <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                    current_line = [word]
                else:
                    # Single word is too long, add it anyway
                    lines.append(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines if lines else [text]
    
    def _get_text_width(self, text: str) -> int:
        """
        Get the width of text in pixels.
        
        Args:
            text: Text to measure
            
        Returns:
            Width in pixels
        """
        # Create temporary draw object for measurement
        temp_img = Image.new('RGB', (1, 1))
        temp_draw = ImageDraw.Draw(temp_img)
        bbox = temp_draw.textbbox((0, 0), text, font=self.message_font)
        return bbox[2] - bbox[0]
    
    def _get_line_height(self) -> int:
        """
        Get the height of a line of text.
        
        Returns:
            Height in pixels
        """
        temp_img = Image.new('RGB', (1, 1))
        temp_draw = ImageDraw.Draw(temp_img)
        bbox = temp_draw.textbbox((0, 0), "Ay", font=self.message_font)
        return bbox[3] - bbox[1]
    
    def _draw_rounded_rectangle(self, draw: ImageDraw.Draw, coords: List[Tuple[int, int]], 
                                 radius: int, fill: Tuple[int, int, int]) -> None:
        """
        Draw a rounded rectangle.
        
        Args:
            draw: ImageDraw object
            coords: [(x1, y1), (x2, y2)] coordinates
            radius: Corner radius
            fill: Fill color
        """
        x1, y1 = coords[0]
        x2, y2 = coords[1]
        
        # Draw rounded rectangle using PIL's built-in method
        draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill)
    
    def _draw_typing_bubble(self, draw: ImageDraw.Draw, img: Image.Image, sender: str, y_position: int) -> None:
        """
        Draw a typing indicator bubble with animated dots.
        
        Args:
            draw: ImageDraw object
            img: PIL Image to paste avatar onto
            sender: 'a' or 'b'
            y_position: Y position to draw at
        """
        is_person_a = (sender == 'a')
        bubble_color = config.COLOR_PERSON_A_BUBBLE if is_person_a else config.COLOR_PERSON_B_BUBBLE
        
        # Calculate position
        avatar_offset = config.AVATAR_SIZE + config.AVATAR_MARGIN if (is_person_a and self.avatar_a) or (not is_person_a and self.avatar_b) else 0
        
        if is_person_a:
            bubble_x = self.width - config.BUBBLE_MARGIN_X - config.TYPING_BUBBLE_WIDTH - avatar_offset
            avatar_x = self.width - config.BUBBLE_MARGIN_X - config.AVATAR_SIZE
        else:
            bubble_x = config.BUBBLE_MARGIN_X + avatar_offset
            avatar_x = config.BUBBLE_MARGIN_X
        
        bubble_y = y_position
        
        # Draw avatar if available
        avatar = self.avatar_a if is_person_a else self.avatar_b
        if avatar:
            img.paste(avatar, (avatar_x, bubble_y), avatar)
        
        # Draw bubble
        self._draw_rounded_rectangle(
            draw,
            [(bubble_x, bubble_y), (bubble_x + config.TYPING_BUBBLE_WIDTH, bubble_y + config.TYPING_BUBBLE_HEIGHT)],
            config.BUBBLE_RADIUS,
            fill=bubble_color
        )
        
        # Draw three dots
        dot_color = config.COLOR_PERSON_A_TEXT if is_person_a else config.COLOR_PERSON_B_TEXT
        center_x = bubble_x + config.TYPING_BUBBLE_WIDTH // 2
        center_y = bubble_y + config.TYPING_BUBBLE_HEIGHT // 2
        
        for i in range(3):
            dot_x = center_x - config.TYPING_DOT_SPACING + i * config.TYPING_DOT_SPACING
            draw.ellipse(
                [dot_x - config.TYPING_DOT_SIZE // 2, center_y - config.TYPING_DOT_SIZE // 2,
                 dot_x + config.TYPING_DOT_SIZE // 2, center_y + config.TYPING_DOT_SIZE // 2],
                fill=dot_color
            )


def create_renderer(video_config: Dict[str, Any], script: Dict[str, Any]) -> Renderer:
    """
    Create a Renderer object from video config and script.
    
    Args:
        video_config: Dictionary with width, height, etc.
        script: Parsed script with person names
        
    Returns:
        Renderer object
    """
    # Get optional profile images from config
    config_dict = script.get('config', {})
    
    return Renderer(
        width=video_config['width'],
        height=video_config['height'],
        person_a=script['person_a'],
        person_b=script['person_b'],
        person_a_image=config_dict.get('person_a_image'),
        person_b_image=config_dict.get('person_b_image')
    )

