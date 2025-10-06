"""
Video Generator - SSH-based remote video generation
Connects to remote machine, modifies prompt.py, runs generation, and transfers video back
"""

import subprocess
import time
from pathlib import Path
import re
from src.config import SSH_SETTINGS


class VideoGenerator:
    """
    Video generator that uses SSH to control a remote machine running sandman
    """

    def __init__(self, ssh_host=None, remote_dir=None):
        """
        Initialize the SSH-based video generator

        Args:
            ssh_host: SSH hostname/alias (from your .ssh/config). Defaults to config.
            remote_dir: Path to sandman directory on remote machine. Defaults to config.
        """
        self.ssh_host = ssh_host or SSH_SETTINGS["host"]
        self.remote_dir = remote_dir or SSH_SETTINGS["remote_dir"]
        self.remote_prompt_file = f"{self.remote_dir}/{SSH_SETTINGS['prompt_file']}"
        self.remote_test_file = f"{self.remote_dir}/{SSH_SETTINGS['test_script']}"
        self.remote_output_file = f"{self.remote_dir}/{SSH_SETTINGS['output_file']}"
        self.generation_timeout = SSH_SETTINGS["generation_timeout"]
        self.transfer_timeout = SSH_SETTINGS["transfer_timeout"]

        self.output_dir = Path("generated_videos")
        self.output_dir.mkdir(exist_ok=True)

    def _run_ssh_command(self, command, capture_output=True, timeout=None):
        """
        Run a command on the remote machine via SSH

        Args:
            command: Command to run
            capture_output: Whether to capture and return output
            timeout: Command timeout in seconds

        Returns:
            subprocess.CompletedProcess result
        """
        ssh_command = ["ssh", self.ssh_host, command]

        try:
            result = subprocess.run(
                ssh_command,
                capture_output=capture_output,
                text=True,
                timeout=timeout,
                check=False
            )
            return result
        except subprocess.TimeoutExpired:
            raise TimeoutError(f"SSH command timed out after {timeout}s: {command}")

    def _update_prompt_file(self, prompt):
        """
        Update the prompt in the remote test.py file

        Args:
            prompt: New prompt text
        """
        # Escape double quotes in the prompt for shell safety
        escaped_prompt = prompt.replace('"', '\\"')

        # Use sed to replace the prompt line in test.py
        # This looks for lines like: prompt = "..."
        sed_command = f'sed -i \'s/^prompt = .*/prompt = "{escaped_prompt}"/\' {self.remote_test_file}'

        print(f"  📝 Updating remote prompt...")
        result = self._run_ssh_command(sed_command)

        if result.returncode != 0:
            raise RuntimeError(f"Failed to update prompt file: {result.stderr}")

    def _run_generation(self):
        """
        Run the video generation script on the remote machine

        Returns:
            bool: True if successful
        """
        print(f"  🎬 Running video generation on remote machine...")
        print(f"     (This may take a while...)")

        # Build the command that activates pyenv sand environment, then runs in nix-shell
        # Need to source pyenv first, then activate sand, then run nix-shell
        command = (
            f"cd {self.remote_dir} && "
            f"eval \"$(pyenv init -)\" && "
            f"eval \"$(pyenv virtualenv-init -)\" && "
            f"pyenv activate sand && "
            f"nix-shell --run 'python test.py'"
        )

        # Run with a long timeout (video generation can take time)
        result = self._run_ssh_command(command, timeout=self.generation_timeout)

        if result.returncode != 0:
            print(f"  ❌ Generation failed!")
            print(f"     stdout: {result.stdout}")
            print(f"     stderr: {result.stderr}")
            return False

        print(f"  ✅ Video generated on remote machine")
        return True

    def _transfer_video(self, local_path):
        """
        Transfer the generated video from remote machine to local

        Args:
            local_path: Where to save the video locally

        Returns:
            bool: True if successful
        """
        print(f"  📥 Transferring video to local machine...")

        # Use rsync for reliable transfer
        rsync_command = [
            "rsync",
            "-avz",
            f"{self.ssh_host}:{self.remote_output_file}",
            str(local_path)
        ]

        try:
            result = subprocess.run(
                rsync_command,
                capture_output=True,
                text=True,
                timeout=self.transfer_timeout,
                check=False
            )

            if result.returncode != 0:
                print(f"  ❌ Transfer failed!")
                print(f"     stderr: {result.stderr}")
                return False

            print(f"  ✅ Video transferred successfully")
            return True

        except subprocess.TimeoutExpired:
            print(f"  ❌ Transfer timed out")
            return False

    def _check_remote_file_exists(self, remote_path):
        """
        Check if a file exists on the remote machine

        Args:
            remote_path: Path to check

        Returns:
            bool: True if file exists
        """
        result = self._run_ssh_command(f"test -f {remote_path} && echo 'exists'")
        return "exists" in result.stdout

    def generate(self, prompt, output_path=None):
        """
        Generate a video from a text prompt using the remote machine

        Args:
            prompt: Text description of the video to generate
            output_path: Where to save the video locally (optional)

        Returns:
            str: Path to generated video file
        """
        if output_path is None:
            timestamp = int(time.time())
            output_path = self.output_dir / f"video_{timestamp}.mp4"
        else:
            output_path = Path(output_path)

        print(f"\n🎬 Generating video via SSH")
        print(f"   Prompt: '{prompt}'")
        print(f"   Local output: {output_path}")
        print()

        try:
            # Step 1: Update the prompt file
            self._update_prompt_file(prompt)

            # Step 2: Run the generation
            if not self._run_generation():
                raise RuntimeError("Video generation failed on remote machine")

            # Step 3: Check if output file was created
            if not self._check_remote_file_exists(self.remote_output_file):
                raise RuntimeError(f"Output file not found: {self.remote_output_file}")

            # Step 4: Transfer the video
            if not self._transfer_video(output_path):
                raise RuntimeError("Failed to transfer video from remote machine")

            # Step 5: Verify local file
            if not output_path.exists():
                raise RuntimeError(f"Local file not created: {output_path}")

            print(f"\n✅ Video generated and transferred successfully!")
            print(f"   {output_path}")

            return str(output_path)

        except Exception as e:
            print(f"\n❌ Error during video generation: {e}")
            raise

    def test_connection(self):
        """
        Test SSH connection and verify remote setup

        Returns:
            bool: True if everything is configured correctly
        """
        print("🔧 Testing remote connection...")

        # Test SSH connection
        result = self._run_ssh_command("echo 'SSH OK'")
        if result.returncode != 0 or "SSH OK" not in result.stdout:
            print("  ❌ SSH connection failed")
            return False
        print("  ✅ SSH connection successful")

        # Check if remote directory exists
        result = self._run_ssh_command(f"test -d {self.remote_dir} && echo 'exists'")
        if "exists" not in result.stdout:
            print(f"  ❌ Remote directory not found: {self.remote_dir}")
            return False
        print(f"  ✅ Remote directory exists")

        # Check if prompt.py exists
        if not self._check_remote_file_exists(self.remote_prompt_file):
            print(f"  ⚠️  Warning: prompt.py not found at {self.remote_prompt_file}")
        else:
            print(f"  ✅ prompt.py found")

        # Check if test.py exists
        if not self._check_remote_file_exists(self.remote_test_file):
            print(f"  ❌ test.py not found at {self.remote_test_file}")
            return False
        print(f"  ✅ test.py found")

        # Check if pyenv is available
        result = self._run_ssh_command("command -v pyenv")
        if result.returncode != 0:
            print("  ⚠️  Warning: pyenv not found in PATH")
        else:
            print("  ✅ pyenv available")

        print("\n✅ All checks passed!")
        return True

    def cleanup_old_videos(self, keep_last_n=10):
        """
        Remove old generated videos to save space (local only)

        Args:
            keep_last_n: Number of recent videos to keep
        """
        videos = sorted(self.output_dir.glob("video_*.mp4"))
        if len(videos) > keep_last_n:
            for video in videos[:-keep_last_n]:
                video.unlink()
                print(f"Deleted old video: {video}")

    def cleanup_remote_output(self):
        """
        Remove the output.mp4 file from remote machine to save space
        """
        result = self._run_ssh_command(f"rm -f {self.remote_output_file}")
        if result.returncode == 0:
            print(f"  🗑️  Cleaned up remote output file")
