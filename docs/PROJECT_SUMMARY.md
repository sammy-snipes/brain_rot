# AI Sports Video Generator - Project Summary

## What Was Built

A complete **reaction-based learning system** for AI video generation that:

1. ✅ Generates sports videos via SSH on your remote GPU machine
2. ✅ Watches your facial reactions in real-time via webcam
3. ✅ Learns which types of plays you enjoy most
4. ✅ Adapts future generations to match your preferences
5. ✅ Provides both web UI and CLI interfaces

## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                     LOCAL MACHINE (Mac)                       │
│                                                               │
│  ┌──────────────┐      ┌───────────────────┐                │
│  │   Webcam     │─────▶│ Reaction Analyzer │                │
│  │              │      │  (DeepFace)       │                │
│  └──────────────┘      └─────────┬─────────┘                │
│                                   │                           │
│                                   ▼                           │
│                          ┌────────────────┐                  │
│                          │ Preference     │                  │
│                          │ Agent          │                  │
│                          │ (Learning)     │                  │
│                          └────────┬───────┘                  │
│                                   │                           │
│                                   ▼                           │
│                          ┌────────────────┐                  │
│                          │ Prompt         │                  │
│                          │ Generator      │                  │
│                          └────────┬───────┘                  │
│                                   │                           │
└───────────────────────────────────┼───────────────────────────┘
                                    │ SSH
                                    ▼
┌──────────────────────────────────────────────────────────────┐
│                REMOTE GPU MACHINE (nixos)                     │
│                                                               │
│  ┌─────────────┐      ┌──────────────┐                       │
│  │ prompt.py   │◀─────│ SSH updates  │                       │
│  │             │      │ prompt       │                       │
│  └──────┬──────┘      └──────────────┘                       │
│         │                                                     │
│         ▼                                                     │
│  ┌─────────────┐                                             │
│  │ test.py     │                                             │
│  │ (sandman)   │                                             │
│  │             │                                             │
│  │ Generates   │                                             │
│  │ video with  │                                             │
│  │ GPU         │                                             │
│  └──────┬──────┘                                             │
│         │                                                     │
│         ▼                                                     │
│  ┌─────────────┐                                             │
│  │ output.mp4  │─────rsync────▶ back to local machine       │
│  └─────────────┘                                             │
└──────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. **video_generator.py** - SSH-based Video Generation
- Connects to remote GPU machine via SSH
- Updates `prompt.py` with new prompts
- Runs `test.py` remotely (with pyenv + nix-shell)
- Transfers generated video back via rsync
- Handles timeouts and error recovery

**Key Features:**
- Automatic prompt file editing
- Environment activation (pyenv/nix-shell)
- Progress tracking
- File verification
- Connection testing

### 2. **reaction_analyzer.py** - Emotion Detection
- Uses DeepFace for facial emotion recognition
- Captures emotions at 0.5s intervals via webcam
- Maps emotions to reward values:
  - Happy: +1.0
  - Surprise: +0.8
  - Neutral: 0.0
  - Sad: -0.3
  - Angry: -0.5
- Background thread for non-blocking capture

### 3. **preference_agent.py** - Learning System
- Tracks performance of each prompt tag
- Implements exploration vs exploitation (80/20 rule)
- Saves/loads learned preferences to JSON
- Calculates average rewards per tag
- Provides detailed statistics

**Learning Algorithm:**
```python
For each video:
  1. Track which tags were used
  2. Compute reward from user reactions
  3. Update each tag's average reward
  4. For next video:
     - 80% chance: use top-performing tags
     - 20% chance: try random tags (exploration)
```

### 4. **prompt_generator.py** - Adaptive Prompts
- Combines base prompts with learned tags
- Sport-specific tag pools (basketball, football, soccer)
- Exploration/exploitation decision making
- Custom tag support

### 5. **main.py** - CLI Application
- Automatic generation loops
- Interactive mode (one video at a time)
- Statistics display
- Sport selection
- Configurable number of generations

### 6. **streamlit_app.py** - Web Interface
- Clean, modern UI
- Manual reaction buttons (if no webcam)
- Live statistics dashboard
- Real-time tag performance table
- Easy sport switching

## Configuration System

All settings centralized in **config.py**:

- **SSH_SETTINGS** - Remote host, paths, timeouts
- **REWARD_MAP** - Emotion to reward mapping
- **SPORTS_TAGS** - Tag pools for each sport
- **BASE_PROMPTS** - Sport-specific base prompts
- **VIDEO_SETTINGS** - Duration, FPS, resolution
- **REACTION_SETTINGS** - Camera, detection interval
- **LEARNING_SETTINGS** - Exploration rate, tag count

## File Organization

```
jailbreak_bot/
├── Core System
│   ├── config.py                    # Central configuration
│   ├── video_generator.py           # SSH video generation
│   ├── reaction_analyzer.py         # Emotion detection
│   ├── preference_agent.py          # Learning engine
│   └── prompt_generator.py          # Prompt creation
│
├── Applications
│   ├── main.py                      # CLI app
│   └── streamlit_app.py             # Web UI
│
├── Testing & Setup
│   ├── test_connection.py           # Test SSH setup
│   ├── test_single_generation.py   # Test single video
│   └── example_custom_model.py     # Integration examples
│
├── Documentation
│   ├── README.md                    # Main documentation
│   ├── QUICKSTART.md                # 5-minute setup guide
│   ├── SETUP.md                     # Detailed setup
│   └── PROJECT_SUMMARY.md           # This file
│
└── Configuration
    ├── requirements.txt             # Python dependencies
    └── .gitignore                   # Git ignore rules
```

## Data Flow

### Initial Setup
```
1. User runs test_connection.py
   → Verifies SSH access
   → Checks remote files exist

2. User runs test_single_generation.py
   → Tests end-to-end generation
   → Confirms video transfer works
```

### Generation Loop
```
1. prompt_generator.build_prompt()
   → Checks if should explore/exploit
   → Selects tags based on learned preferences
   → Builds complete prompt string

2. video_generator.generate(prompt)
   → SSH into remote machine
   → Update prompt.py with sed command
   → Run: cd sandman && pyenv activate sand && nix-shell --run 'python test.py'
   → Wait for output.mp4
   → rsync video back to local machine

3. Play video + capture reactions
   → OpenCV displays video
   → reaction_analyzer captures emotions via webcam
   → Emotions logged with timestamps

4. preference_agent.update_preferences()
   → Compute reward from reactions
   → Update tag statistics
   → Save to preferences.json

5. Loop back to step 1
```

## Key Features Implemented

### ✅ Remote Video Generation
- SSH connection management
- Automatic prompt file editing
- Remote command execution
- Environment activation (pyenv + nix-shell)
- Video file transfer via rsync
- Timeout handling
- Error recovery

### ✅ Emotion Detection
- Real-time webcam capture
- DeepFace integration
- Background thread processing
- Emotion to reward mapping
- Temporal tracking (timestamps)

### ✅ Learning System
- Tag performance tracking
- Exploration vs exploitation
- Persistent storage (JSON)
- Statistical analysis
- Adaptive prompt generation

### ✅ User Interfaces
- **CLI**: Automatic loops, interactive mode, statistics
- **Web UI**: Streamlit dashboard, manual feedback, live stats

### ✅ Configuration
- Centralized config file
- Easy customization
- Sport-specific settings
- Reward tuning
- SSH settings

### ✅ Testing & Debugging
- Connection test script
- Single generation test
- Detailed error messages
- Progress tracking
- Verbose logging

## Customization Points

### 1. Change Remote Setup
Edit `config.py`:
```python
SSH_SETTINGS = {
    "host": "your-server",
    "remote_dir": "/your/path",
}
```

### 2. Adjust Remote Command
Edit `video_generator.py` line 98:
```python
command = f"cd {self.remote_dir} && your-activation-command && python test.py"
```

### 3. Add Custom Tags
Edit `config.py`:
```python
SPORTS_TAGS = {
    "basketball": [..., "your new tag"],
}
```

### 4. Tune Rewards
Edit `config.py`:
```python
REWARD_MAP = {
    "happy": 2.0,  # Make smiles worth more
}
```

### 5. Adjust Learning
Edit `config.py`:
```python
LEARNING_SETTINGS = {
    "exploration_rate": 0.3,  # More exploration
}
```

## Dependencies

**Core:**
- opencv-python - Video playback and webcam capture
- deepface - Facial emotion recognition
- tensorflow - Backend for DeepFace

**Web UI (Optional):**
- streamlit - Web interface

**System:**
- subprocess - SSH/rsync execution
- pathlib - File path handling
- json - Preference persistence

## Security Considerations

- Uses SSH key authentication (no passwords)
- File modification limited to `prompt.py`
- No sudo/elevated permissions required
- Local file writes restricted to project directory
- Configurable timeouts prevent hanging

## Performance Characteristics

- **Video Generation**: Depends on remote GPU (5-300s typical)
- **Video Transfer**: Depends on network (~2-10s for 5s video)
- **Emotion Detection**: ~0.1-0.2s per frame
- **Learning Update**: <0.01s
- **Total Loop**: ~60-300s per video

## Testing Workflow

1. **Connection Test** (`test_connection.py`)
   - SSH connectivity
   - File existence
   - Permission verification

2. **Single Generation** (`test_single_generation.py`)
   - End-to-end generation
   - File transfer
   - Local playback

3. **Full Loop** (`main.py` or `streamlit_app.py`)
   - Multiple generations
   - Learning accumulation
   - Statistics tracking

## Next Steps for Users

1. Run `python test_connection.py` to verify setup
2. Run `python test_single_generation.py` to test generation
3. Try `streamlit run streamlit_app.py` for easy testing
4. Generate 5-10 videos to build initial preferences
5. Monitor statistics to see learning progress
6. Customize tags and settings as needed

## Extensibility

The system is designed to be extended:

- **New sports**: Add to `SPORTS_TAGS` in config
- **New emotions**: Update `REWARD_MAP`
- **Different models**: Swap remote command
- **Multiple machines**: Create multiple generator instances
- **Advanced RL**: Replace preference agent with RL algorithm
- **Voice analysis**: Add to reaction analyzer
- **Multi-user**: Add user profile system

---

**Status**: ✅ Complete and ready to use!

**Last Updated**: October 4, 2024
