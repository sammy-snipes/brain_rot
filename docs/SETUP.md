# Setup Guide - SSH Remote Video Generation

This guide will help you set up the AI Sports Video Generator with your remote GPU machine.

## Prerequisites

- SSH access to a remote machine with GPU
- The sandman video generation project set up on the remote machine
- Python 3.8+ on your local machine

## Step-by-Step Setup

### 1. Configure SSH Access

Make sure you can SSH into your remote machine without a password (using SSH keys):

```bash
# Test SSH connection
ssh nixos

# If you need to set up SSH keys:
ssh-keygen -t ed25519
ssh-copy-id nixos
```

**Optional:** Add an entry to `~/.ssh/config` for easier access:

```
Host nixos
    HostName 192.168.1.100  # Your actual IP or hostname
    User sammysnipes
    IdentityFile ~/.ssh/id_ed25519
```

### 2. Verify Remote Machine Setup

Your remote machine should have this structure:

```
/home/sammysnipes/Desktop/personal/sandman/
├── prompt.py       # Must contain: prompt = "some text"
├── test.py         # Your video generation script
└── output.mp4      # Created by test.py when it runs
```

**Important:** The `prompt.py` file must have a line like this:
```python
prompt = "a guy in football breaking his femur"
```

The system will automatically modify this line with new prompts.

### 3. Install Local Dependencies

On your **local machine**:

```bash
cd /Users/kieranclarke/Documents/jailbreak_bot
pip install -r requirements.txt
```

### 4. Configure Settings

Edit [`config.py`](config.py) if your setup is different:

```python
SSH_SETTINGS = {
    "host": "nixos",  # Change to your SSH host
    "remote_dir": "/home/sammysnipes/Desktop/personal/sandman",  # Change to your path
    "prompt_file": "prompt.py",
    "test_script": "test.py",
    "output_file": "output.mp4",
    "generation_timeout": 600,   # Increase if generation takes longer
    "transfer_timeout": 120
}
```

### 5. Test the Connection

```bash
python test_connection.py
```

You should see:
```
✅ SSH connection successful
✅ Remote directory exists
✅ prompt.py found
✅ test.py found
✅ All checks passed!
```

If any checks fail, fix them before proceeding.

### 6. Test Video Generation

Try generating a single video to verify everything works:

```python
from video_generator import VideoGenerator

generator = VideoGenerator()
video_path = generator.generate("basketball player making a slam dunk")
print(f"Video saved to: {video_path}")
```

### 7. Run the Full Application

Once the test succeeds, you're ready to run the full app:

```bash
# Web interface
streamlit run streamlit_app.py

# Or command line
python main.py --sport basketball --num-generations 5
```

## Troubleshooting

### SSH Connection Issues

**Problem:** `SSH connection failed`

**Solutions:**
- Verify you can manually SSH: `ssh nixos`
- Check SSH keys are set up: `ssh-add -l`
- Test with verbose mode: `ssh -v nixos`

### Remote Directory Not Found

**Problem:** `Remote directory not found`

**Solutions:**
- SSH into the machine and verify the path exists
- Update `SSH_SETTINGS["remote_dir"]` in [`config.py`](config.py)

### prompt.py Not Found

**Problem:** `prompt.py not found`

**Solutions:**
- Create the file on the remote machine:
  ```bash
  ssh nixos 'echo "prompt = \"test prompt\"" > /home/sammysnipes/Desktop/personal/sandman/prompt.py'
  ```

### Video Generation Times Out

**Problem:** `SSH command timed out`

**Solutions:**
- Increase timeout in [`config.py`](config.py):
  ```python
  SSH_SETTINGS = {
      ...
      "generation_timeout": 1200,  # 20 minutes instead of 10
  }
  ```

### pyenv Not Found

**Problem:** `pyenv not found in PATH`

**Solutions:**
- Update the generation command in [`video_generator.py`](video_generator.py) line 98:
  ```python
  # If you don't use pyenv:
  command = f"cd {self.remote_dir} && nix-shell --run 'python test.py'"

  # If you don't use nix-shell:
  command = f"cd {self.remote_dir} && python test.py"
  ```

### Transfer Failed

**Problem:** `Transfer failed` or `Transfer timed out`

**Solutions:**
- Verify rsync is installed: `which rsync`
- Test manual transfer:
  ```bash
  rsync -avz nixos:/home/sammysnipes/Desktop/personal/sandman/output.mp4 ./test.mp4
  ```
- Check network connection
- Increase transfer timeout in config

## Advanced Configuration

### Custom Remote Commands

If your remote setup is different, modify the command in [`video_generator.py`](video_generator.py):

```python
def _run_generation(self):
    # Example: Using conda instead of pyenv
    command = f"cd {self.remote_dir} && conda activate myenv && python test.py"

    # Example: Using Docker
    command = f"docker run --gpus all -v {self.remote_dir}:/workspace myimage python test.py"

    # Example: Simple python (no environment)
    command = f"cd {self.remote_dir} && python3 test.py"
```

### Multiple Remote Machines

You can create different generator instances for different machines:

```python
from video_generator import VideoGenerator

gpu1 = VideoGenerator(ssh_host="gpu-server-1", remote_dir="/path/to/sandman1")
gpu2 = VideoGenerator(ssh_host="gpu-server-2", remote_dir="/path/to/sandman2")

# Use whichever is available
video1 = gpu1.generate("basketball slam dunk")
video2 = gpu2.generate("football touchdown")
```

## Security Notes

- Never commit SSH private keys
- Use SSH key authentication (not passwords)
- Consider using SSH connection multiplexing for faster connections
- The system modifies files on the remote machine - ensure you trust the setup

## Next Steps

Once everything is working:

1. Start with a few test generations to verify quality
2. Adjust sport tags in [`config.py`](config.py) to match your preferences
3. Run the learning loop and let it adapt to your reactions!
4. Monitor the statistics to see which tags perform best

Happy generating! 🏀🎬
