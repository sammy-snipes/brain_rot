# Quick Start Guide

Get your AI Sports Video Generator running in 5 minutes!

## Your Workflow

Your current manual process:
```bash
ssh nixos
cd sandman
nvim prompt.py  # Edit: prompt = "a guy in football breaking his femur"
pyenv activate sand
nix-shell
python test.py
# Wait for video...
# Download with rsync
```

**Now automated to:**
```python
generator.generate("a guy in football breaking his femur")
# Video automatically appears in generated_videos/
```

## 5-Minute Setup

### 1. Install Dependencies (1 min)

```bash
cd /Users/kieranclarke/Documents/jailbreak_bot
pip install -r requirements.txt
```

### 2. Verify SSH Works (1 min)

```bash
# Test that you can SSH without password
ssh nixos

# If that works, you're good!
# If not, set up SSH keys:
ssh-copy-id nixos
```

### 3. Test Connection (1 min)

```bash
python test_connection.py
```

Expected output:
```
✅ SSH connection successful
✅ Remote directory exists
✅ prompt.py found
✅ test.py found
✅ All checks passed!
```

### 4. Generate Test Video (2 min)

```bash
python test_single_generation.py
```

This will:
1. SSH into `nixos`
2. Update `prompt.py` with a test prompt
3. Run `test.py` on the remote machine
4. Transfer the video back
5. Save it to `generated_videos/`

### 5. Run the Full App! (0 min)

```bash
streamlit run streamlit_app.py
```

Now click "Generate New Video" and watch the magic happen! 🎬

## Troubleshooting

### "SSH connection failed"

Make sure you can manually SSH:
```bash
ssh nixos
```

If that doesn't work, check your SSH config or set up keys.

### "Remote directory not found"

Edit the path in [config.py](config.py):
```python
SSH_SETTINGS = {
    "remote_dir": "/your/actual/path/to/sandman",
    ...
}
```

### "prompt.py not found"

Create it on the remote machine:
```bash
ssh nixos 'echo "prompt = \"test\"" > /home/sammysnipes/Desktop/personal/sandman/prompt.py'
```

### "Generation timeout"

Your video generation might take longer than 10 minutes. Increase timeout in [config.py](config.py):
```python
SSH_SETTINGS = {
    ...
    "generation_timeout": 1200,  # 20 minutes
}
```

## What Each File Does

- **config.py** - All settings (SSH host, paths, tags)
- **video_generator.py** - Handles SSH and video generation
- **reaction_analyzer.py** - Watches your face via webcam
- **preference_agent.py** - Learns what you like
- **prompt_generator.py** - Creates prompts based on learning
- **main.py** - CLI app
- **streamlit_app.py** - Web UI

## Customization

### Change SSH Settings

Edit [config.py](config.py):
```python
SSH_SETTINGS = {
    "host": "your-gpu-server",  # Your SSH host
    "remote_dir": "/path/to/sandman",
}
```

### Add Custom Sports Tags

Edit [config.py](config.py):
```python
SPORTS_TAGS = {
    "basketball": [
        "slam dunk", "three pointer",
        "your custom tag here",  # Add this!
    ]
}
```

### Adjust Remote Command

If you don't use pyenv/nix-shell, edit [video_generator.py](video_generator.py) line 98:
```python
# Original:
command = f"cd {self.remote_dir} && pyenv activate sand && nix-shell --run 'python test.py'"

# Simple version:
command = f"cd {self.remote_dir} && python test.py"

# With conda:
command = f"cd {self.remote_dir} && conda activate myenv && python test.py"
```

## Usage Examples

### Generate One Video
```bash
python test_single_generation.py "basketball slam dunk"
```

### Run Learning Loop (10 videos)
```bash
python main.py --sport basketball --num-generations 10
```

### Web Interface
```bash
streamlit run streamlit_app.py
```

### View Statistics
```bash
python main.py --stats
```

## How the Learning Works

1. **First video** - Random tags (exploration)
2. **You react** - Webcam detects if you smiled, frowned, etc.
3. **System learns** - Tags in videos you liked get higher scores
4. **Next video** - Uses more tags from videos you enjoyed
5. **Repeat** - Gets better at generating videos you'll love!

## Need More Help?

- **Detailed setup**: See [SETUP.md](SETUP.md)
- **Full documentation**: See [README.md](README.md)
- **Example integrations**: See [example_custom_model.py](example_custom_model.py)

---

Ready to start? Run:
```bash
python test_connection.py
```
