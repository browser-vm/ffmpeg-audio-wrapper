import os
import platform
import subprocess
import re
import sys
from typing import Callable, Optional, Dict, Any

class FFmpegNotFoundError(FileNotFoundError):
    """Raised when the platform-specific pre-compiled binary is missing or unsupported."""
    pass

class AudioConverter:
    """Handles audio transcoding and manipulation using a streamlined FFmpeg binary."""

    def __init__(self, custom_binary_path: Optional[str] = None):
        """
        Initializes the AudioConverter.
        
        :param custom_binary_path: Optional override path to a custom FFmpeg binary.
                                   If None, resolves to the bundled architecture-specific binary.
        """
        if custom_binary_path:
            self.binary_path = custom_binary_path
        else:
            self.binary_path = self._resolve_bundled_binary()
            
        if not os.path.exists(self.binary_path):
            raise FFmpegNotFoundError(
                f"Resolved FFmpeg binary path does not exist: {self.binary_path}"
            )
            
        # Ensure the binary is executable on Unix environments
        if os.name == "posix":
            try:
                os.chmod(self.binary_path, 0o755)
            except Exception as e:
                # Log or handle warning if permission cannot be altered directly
                sys.stderr.write(f"Warning: Could not set executable permissions on {self.binary_path}: {e}\n")

    def _resolve_bundled_binary(self) -> str:
        """
        Detects the current host operating system and CPU architecture,
        returning the path to the bundled matching pre-compiled FFmpeg binary.
        """
        base_dir = os.path.dirname(os.path.abspath(__file__))
        system = platform.system().lower()
        machine = platform.machine().lower()

        if system == "linux" and ("x86_64" in machine or "amd64" in machine):
            return os.path.join(base_dir, "bin", "linux_x64", "ffmpeg")
        else:
            raise FFmpegNotFoundError(f"Currently only Linux x86_64 is supported. Detected: {system} {machine}")

    def get_duration(self, file_path: str) -> float:
        """
        Quickly queries the duration of an audio file using the stripped down binary.
        Uses a short pass to extract metadata duration.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Input file not found: {file_path}")

        # Call FFmpeg without output files to get input metadata stream on stderr
        cmd = [self.binary_path, "-i", file_path]
        process = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        _, stderr = process.communicate()

        # Search for pattern: Duration: 00:01:23.45
        duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", stderr)
        if duration_match:
            hours = int(duration_match.group(1))
            minutes = int(duration_match.group(2))
            seconds = float(duration_match.group(3))
            return (hours * 3600) + (minutes * 60) + seconds
            
        return 0.0

    def convert(
        self,
        input_path: str,
        output_path: str,
        sample_rate: Optional[int] = None,
        channels: Optional[int] = None,
        bitrate: Optional[str] = None,
        extra_args: Optional[list] = None,
        progress_callback: Optional[Callable[[float, str, str], None]] = None
    ) -> bool:
        """
        Transcodes audio from an input format to an output format.
        
        :param input_path: Path to source audio file.
        :param output_path: Path to target destination file.
        :param sample_rate: Optional sample rate conversion (e.g., 44100, 48000).
        :param channels: Optional audio channel configurations (e.g., 1 for mono, 2 for stereo).
        :param bitrate: Optional encoder target bitrate (e.g., '192k', '320k').
        :param extra_args: Optional extra manual FFmpeg CLI parameters.
        :param progress_callback: Optional function hook (percentage: float, speed: str, time_elapsed: str)
        :return: True if conversion succeeds, False/Raises on failure.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file does not exist: {input_path}")

        # Pre-calculate duration to gauge progress
        total_duration = self.get_duration(input_path) if progress_callback else 0.0

        # Construct minimal FFmpeg command
        cmd = [self.binary_path, "-y", "-i", input_path]

        if sample_rate:
            cmd.extend(["-ar", str(sample_rate)])
        if channels:
            cmd.extend(["-ac", str(channels)])
        if bitrate:
            cmd.extend(["-ab", bitrate])
        if extra_args:
            cmd.extend(extra_args)

        # Output path
        cmd.append(output_path)

        # Setup standard subprocess call
        # Redirect stderr to pipe to parse progressive metrics
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True
        )

        time_pattern = re.compile(r"time=(\d+):(\d+):(\d+\.\d+)")
        speed_pattern = re.compile(r"speed=\s*(\d+\.?\d*x)")

        while True:
            # FFmpeg reports progress on standard error
            line = process.stderr.readline()
            if not line and process.poll() is not None:
                break
                
            if progress_callback and total_duration > 0.0:
                time_match = time_pattern.search(line)
                speed_match = speed_pattern.search(line)
                
                if time_match:
                    h, m, s = int(time_match.group(1)), int(time_match.group(2)), float(time_match.group(3))
                    current_time_seconds = (h * 3600) + (m * 60) + s
                    percentage = min((current_time_seconds / total_duration) * 100, 100.0)
                    
                    speed = speed_match.group(1) if speed_match else "1.0x"
                    time_str = f"{h:02d}:{m:02d}:{s:05.2f}"
                    
                    progress_callback(percentage, speed, time_str)

        # Wait for actual program termination
        return_code = process.wait()
        
        if return_code != 0:
            remaining_err = process.stderr.read()
            raise RuntimeError(f"FFmpeg execution failed with code {return_code}. Details:\n{remaining_err}")

        return True