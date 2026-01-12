"""
Timeline calculator that maps frames to visible messages.
"""

from typing import Dict, List, Any, Tuple, Optional


class MessageEvent:
    """Represents a timed event (typing bubble or message appearance)."""
    def __init__(self, event_type: str, message_index: int, frame_start: int, frame_end: int):
        self.event_type = event_type  # 'typing' or 'message'
        self.message_index = message_index
        self.frame_start = frame_start
        self.frame_end = frame_end


class Timeline:
    """
    Represents the video timeline with frame-to-message mappings.
    """
    
    def __init__(self, script: Dict[str, Any], fps: int, hold_at_end: float):
        """
        Build the timeline from a script.
        
        Args:
            script: Parsed script dictionary
            fps: Frames per second
            hold_at_end: Duration to hold final frame (seconds)
        """
        self.fps = fps
        self.messages = script['messages']
        self.hold_at_end = hold_at_end
        
        # Build events timeline (typing + messages)
        self.events = self._calculate_events()
        self.total_frames = self._calculate_total_frames()
    
    def _calculate_events(self) -> List[MessageEvent]:
        """
        Calculate all timeline events (typing bubbles and message appearances).
        
        Returns:
            List of MessageEvent objects in chronological order
        """
        events = []
        current_time = 0.0
        
        for i, msg in enumerate(self.messages):
            # Add typing event if typing_duration is specified
            if 'typing_duration' in msg and msg['typing_duration'] > 0:
                typing_start = int(current_time * self.fps)
                typing_duration = msg['typing_duration']
                typing_end = int((current_time + typing_duration) * self.fps)
                
                events.append(MessageEvent('typing', i, typing_start, typing_end))
                current_time += typing_duration
            
            # Add message appearance event
            msg_start = int(current_time * self.fps)
            current_time += msg['delay_after']
            msg_end = int(current_time * self.fps)
            
            events.append(MessageEvent('message', i, msg_start, msg_end))
        
        return events
    
    def _calculate_total_frames(self) -> int:
        """Calculate total frames including hold_at_end."""
        if not self.events:
            return 0
        
        last_event = self.events[-1]
        return last_event.frame_end + int(self.hold_at_end * self.fps)
    
    def get_visible_messages(self, frame_num: int) -> List[Tuple[int, Dict[str, Any]]]:
        """
        Get all messages that should be visible at the given frame.
        
        Args:
            frame_num: The frame number (0-indexed)
            
        Returns:
            List of tuples (message_index, message_dict) that are visible
        """
        visible = []
        
        for event in self.events:
            if event.event_type == 'message' and frame_num >= event.frame_start:
                visible.append((event.message_index, self.messages[event.message_index]))
        
        return visible
    
    def get_typing_indicator(self, frame_num: int) -> Optional[Tuple[int, str]]:
        """
        Get the typing indicator that should be shown at the given frame.
        
        Args:
            frame_num: The frame number (0-indexed)
            
        Returns:
            Tuple of (message_index, sender) if typing should be shown, None otherwise
        """
        for event in self.events:
            if event.event_type == 'typing':
                if event.frame_start <= frame_num < event.frame_end:
                    msg = self.messages[event.message_index]
                    return (event.message_index, msg['sender'])
        
        return None
    
    def get_total_frames(self) -> int:
        """
        Get the total number of frames in the video.
        
        Returns:
            Total frame count
        """
        return self.total_frames
    
    def get_duration(self) -> float:
        """
        Get the total duration of the video in seconds.
        
        Returns:
            Duration in seconds
        """
        return self.total_frames / self.fps if self.fps > 0 else 0.0


def create_timeline(script: Dict[str, Any], video_config: Dict[str, Any]) -> Timeline:
    """
    Create a Timeline object from a script and video config.
    
    Args:
        script: Parsed script dictionary
        video_config: Dictionary with fps, width, height, hold_at_end
        
    Returns:
        Timeline object
    """
    return Timeline(
        script=script,
        fps=video_config['fps'],
        hold_at_end=video_config['hold_at_end']
    )

