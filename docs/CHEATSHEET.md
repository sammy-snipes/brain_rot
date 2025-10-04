# Quick Command Reference

## 🚀 First Time Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test SSH connection
python test_connection.py

# 3. Generate test video
python test_single_generation.py
```

## 🎬 Running the App

```bash
# Web UI (recommended)
streamlit run streamlit_app.py

# CLI automatic mode
python main.py --sport basketball --num-generations 10

# CLI interactive mode
python main.py --interactive

# Show statistics
python main.py --stats
```

## 🔧 Common Customizations

### Change SSH Host
Edit `config.py`:
```python
SSH_SETTINGS = {
    "host": "your-gpu-machine",
    "remote_dir": "/path/to/sandman",
}
```

### Add Custom Tags
Edit `config.py`:
```python
SPORTS_TAGS = {
    "basketball": [
        "slam dunk",
        "your custom tag",  # Add here
    ]
}
```

### Adjust Timeouts
Edit `config.py`:
```python
SSH_SETTINGS = {
    ...
    "generation_timeout": 1200,  # 20 minutes
}
```

### Change Remote Command
Edit `video_generator.py` line 98:
```python
# Without pyenv/nix-shell:
command = f"cd {self.remote_dir} && python test.py"
```

## 🐛 Troubleshooting

```bash
# Test SSH manually
ssh nixos

# Check remote files
ssh nixos "ls -la ~/Desktop/personal/sandman/"

# Manual generation test
ssh nixos "cd ~/Desktop/personal/sandman && python test.py"

# Manual file transfer
rsync -avz nixos:~/Desktop/personal/sandman/output.mp4 ./test.mp4
```

## 📊 File Locations

```
Local Machine:
  - Generated videos: ./generated_videos/
  - Learning data: ./preferences.json
  - Config: ./config.py

Remote Machine (nixos):
  - Sandman dir: /home/sammysnipes/Desktop/personal/sandman/
  - Prompt file: /home/sammysnipes/Desktop/personal/sandman/prompt.py
  - Output: /home/sammysnipes/Desktop/personal/sandman/output.mp4
```

## 🎯 Quick Tests

```bash
# Test single custom prompt
python test_single_generation.py "basketball slam dunk, slow motion"

# Generate 3 videos and see learning
python main.py --num-generations 3

# Reset all learning data
rm preferences.json
```

## 💡 Tips

- First 3-5 videos should explore (random tags)
- Good lighting helps emotion detection
- Face the camera while watching videos
- Check stats after 10 videos to see learning
- Customize tags based on what you like

## 📚 Documentation

- **QUICKSTART.md** - 5-minute setup
- **SETUP.md** - Detailed setup guide
- **README.md** - Full documentation
- **PROJECT_SUMMARY.md** - Technical overview
