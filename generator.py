"""
Main entry point for the chat video generator.
Orchestrates the entire pipeline from JSON to video.
"""

import sys
import argparse
from typing import Iterator
from PIL import Image

from parser import load_script, get_video_config, ValidationError
from timeline import create_timeline
from renderer import create_renderer
from encoder import encode_video, EncodingError


def generate_frames(script: dict, video_config: dict) -> Iterator[Image.Image]:
    """
    Generator that yields frames for the video.
    
    Args:
        script: Parsed script dictionary
        video_config: Video configuration dictionary
        
    Yields:
        PIL Image objects for each frame
    """
    # Create timeline and renderer
    timeline = create_timeline(script, video_config)
    renderer = create_renderer(video_config, script)
    
    total_frames = timeline.get_total_frames()
    print(f"Generating {total_frames} frames ({timeline.get_duration():.2f} seconds)...")
    
    # Generate each frame
    for frame_num in range(total_frames):
        # Get visible messages for this frame
        visible_messages = timeline.get_visible_messages(frame_num)
        
        # Get typing indicator if present
        typing_indicator = timeline.get_typing_indicator(frame_num)
        
        # Render the frame
        frame = renderer.render_frame(visible_messages, typing_indicator)
        
        # Progress indicator
        if (frame_num + 1) % 30 == 0 or frame_num == total_frames - 1:
            progress = (frame_num + 1) / total_frames * 100
            print(f"  Rendering: {frame_num + 1}/{total_frames} frames ({progress:.1f}%)", end='\r')
        
        yield frame
    
    print()  # New line after progress
    print("Encoding with ffmpeg (may take 10-60 seconds)...", flush=True)


def main():
    """
    Main entry point.
    """
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Generate vertical chat-style videos from JSON scripts.'
    )
    parser.add_argument(
        'input',
        help='Path to input JSON script file'
    )
    parser.add_argument(
        'output',
        help='Path to output video file (e.g., output.mp4)'
    )
    
    args = parser.parse_args()
    
    try:
        # Load and validate script
        print(f"Loading script: {args.input}")
        script = load_script(args.input)
        video_config = get_video_config(script)
        
        print(f"Video config: {video_config['width']}x{video_config['height']} @ {video_config['fps']} FPS")
        print(f"Messages: {len(script['messages'])}")
        
        # Generate frames and encode video
        print(f"Starting video generation: {args.output}")
        print()
        
        frames = generate_frames(script, video_config)
        
        encode_video(
            output_path=args.output,
            frames=frames,
            width=video_config['width'],
            height=video_config['height'],
            fps=video_config['fps']
        )
        
        print()
        print(f"✓ Video created successfully: {args.output}")
        return 0
    
    except ValidationError as e:
        print(f"Error: Invalid script - {e}", file=sys.stderr)
        return 1
    
    except EncodingError as e:
        print(f"Error: Encoding failed - {e}", file=sys.stderr)
        return 1
    
    except FileNotFoundError as e:
        print(f"Error: File not found - {e}", file=sys.stderr)
        return 1
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

