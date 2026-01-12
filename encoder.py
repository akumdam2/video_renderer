"""
FFmpeg wrapper for video encoding.
"""

import subprocess
import sys
import threading
from typing import Iterator
from PIL import Image
import io


class EncodingError(Exception):
    """Raised when video encoding fails."""
    pass


class VideoEncoder:
    """
    Encodes frames into a video file using ffmpeg.
    """
    
    def __init__(self, output_path: str, width: int, height: int, fps: int):
        """
        Initialize the video encoder.
        
        Args:
            output_path: Path to output video file
            width: Frame width in pixels
            height: Frame height in pixels
            fps: Frames per second
        """
        self.output_path = output_path
        self.width = width
        self.height = height
        self.fps = fps
        self.process = None
        self.stderr_thread = None
    
    def _consume_stderr(self):
        """Consume stderr output to prevent pipe buffer from filling."""
        if self.process and self.process.stderr:
            for line in iter(self.process.stderr.readline, b''):
                pass  # Just consume it, don't print
            self.process.stderr.close()
    
    def start(self) -> None:
        """
        Start the ffmpeg process.
        
        Raises:
            EncodingError: If ffmpeg cannot be started
        """
        ffmpeg_cmd = [
            'ffmpeg',
            '-y',  # Overwrite output file
            '-f', 'rawvideo',
            '-vcodec', 'rawvideo',
            '-s', f'{self.width}x{self.height}',
            '-pix_fmt', 'rgb24',
            '-r', str(self.fps),
            '-i', '-',  # Read from stdin
            '-an',  # No audio
            '-vcodec', 'libx264',
            '-pix_fmt', 'yuv420p',
            '-preset', 'medium',
            '-crf', '23',
            '-loglevel', 'error',  # Only show errors
            self.output_path
        ]
        
        try:
            self.process = subprocess.Popen(
                ffmpeg_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Start a thread to consume stderr to prevent blocking
            self.stderr_thread = threading.Thread(target=self._consume_stderr, daemon=True)
            self.stderr_thread.start()
            
        except FileNotFoundError:
            raise EncodingError(
                "ffmpeg not found. Please install ffmpeg and ensure it's in your PATH."
            )
        except Exception as e:
            raise EncodingError(f"Failed to start ffmpeg: {e}")
    
    def write_frame(self, frame: Image.Image) -> None:
        """
        Write a single frame to the video.
        
        Args:
            frame: PIL Image object
            
        Raises:
            EncodingError: If frame cannot be written
        """
        if self.process is None:
            raise EncodingError("Encoder not started. Call start() first.")
        
        # Convert PIL Image to raw RGB bytes
        if frame.mode != 'RGB':
            frame = frame.convert('RGB')
        
        try:
            self.process.stdin.write(frame.tobytes())
        except Exception as e:
            raise EncodingError(f"Failed to write frame: {e}")
    
    def finish(self) -> None:
        """
        Finish encoding and close the video file.
        
        Raises:
            EncodingError: If encoding fails
        """
        if self.process is None:
            return
        
        try:
            # Close stdin to signal end of input
            self.process.stdin.close()
            
            # Wait for ffmpeg to finish
            print("Finalizing...", end='', flush=True)
            self.process.wait()
            
            # Check for errors
            if self.process.returncode != 0:
                raise EncodingError(f"ffmpeg failed with return code {self.process.returncode}")
            
            print(" Done!", flush=True)
        
        except EncodingError:
            raise
        except Exception as e:
            raise EncodingError(f"Failed to finish encoding: {e}")
        finally:
            if self.process.stdout:
                self.process.stdout.close()
            self.process = None


def encode_video(output_path: str, frames: Iterator[Image.Image], 
                 width: int, height: int, fps: int) -> None:
    """
    Encode a sequence of frames into a video file.
    
    Args:
        output_path: Path to output video file
        frames: Iterator of PIL Image objects
        width: Frame width
        height: Frame height
        fps: Frames per second
        
    Raises:
        EncodingError: If encoding fails
    """
    encoder = VideoEncoder(output_path, width, height, fps)
    encoder.start()
    
    try:
        for frame in frames:
            encoder.write_frame(frame)
    finally:
        encoder.finish()

