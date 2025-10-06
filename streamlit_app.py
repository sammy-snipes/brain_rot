"""
Streamlit Web Interface - FULL AUTO MODE
Continuously: Generate → Play → Detect Emotions → Learn → Repeat

Run with: streamlit run streamlit_app_full_auto.py
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import tensorflow as tf
del tf

import streamlit as st
import time
import cv2
import threading
from pathlib import Path
from src.preference_agent import PreferenceAgent
from src.prompt_generator import PromptGenerator
from src.video_generator import VideoGenerator
from src.reaction_analyzer import ReactionAnalyzer
from src.config import REWARD_MAP

st.set_page_config(
    page_title="AI Sports Video Generator - Full Auto",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'initialized' not in st.session_state:
    st.session_state.initialized = True
    st.session_state.current_video = None
    st.session_state.generation_count = 0
    st.session_state.current_sport = "basketball"
    st.session_state.preference_agent = PreferenceAgent()
    st.session_state.prompt_generator = PromptGenerator(sport="basketball")
    st.session_state.video_generator = VideoGenerator()
    st.session_state.reaction_analyzer = ReactionAnalyzer()
    st.session_state.auto_running = False
    st.session_state.current_emotion = "neutral"
    st.session_state.status_message = "Ready to start"
    st.session_state.loop_count = 0

preference_agent = st.session_state.preference_agent
prompt_generator = st.session_state.prompt_generator
video_generator = st.session_state.video_generator
reaction_analyzer = st.session_state.reaction_analyzer

# Title
st.title("🤖 AI Sports Video Generator - Full Auto Mode")
st.markdown("*Set it and forget it - The AI continuously learns your preferences*")

# Sidebar
with st.sidebar:
    st.header("⚙️ Auto Generation Settings")

    sport = st.selectbox(
        "Sport",
        ["basketball", "football", "soccer"],
        index=["basketball", "football", "soccer"].index(st.session_state.current_sport)
    )

    if sport != st.session_state.current_sport:
        st.session_state.current_sport = sport
        prompt_generator.set_sport(sport)

    st.divider()

    num_loops = st.number_input("Number of videos to generate", min_value=1, max_value=100, value=10)
    watch_duration = st.slider("Watch duration per video (seconds)", 5, 60, 15)

    st.divider()

    if not st.session_state.auto_running:
        if st.button("🚀 Start Auto Learning Loop", use_container_width=True, type="primary"):
            st.session_state.auto_running = True
            st.session_state.current_loop = 0
            st.session_state.target_loops = num_loops
            st.session_state.watch_duration = watch_duration
            st.rerun()
    else:
        st.warning("⏳ Auto loop is running...")
        if st.button("⏹️ Stop", use_container_width=True):
            st.session_state.auto_running = False
            reaction_analyzer.stop()
            st.rerun()

    st.divider()

    # Stats
    st.header("📊 Statistics")
    st.metric("Loops Completed", st.session_state.loop_count)
    st.metric("Total Videos", st.session_state.generation_count)

    summary = preference_agent.get_summary()
    if summary != "No generations yet":
        st.metric("Average Reward", f"{summary['average_reward']:.3f}")
        st.metric("Unique Tags Tried", summary["unique_tags_tried"])

        if summary["top_tags"]:
            st.markdown("**Top Performing Tags:**")
            for tag in summary["top_tags"][:5]:
                st.markdown(f"- {tag}")

    st.divider()

    if st.button("🔄 Reset All Learning", use_container_width=True):
        preference_agent.reset()
        st.session_state.generation_count = 0
        st.session_state.loop_count = 0
        st.success("Reset complete!")
        st.rerun()

# Main area
col1, col2 = st.columns([3, 2])

with col1:
    st.header("Current Status")

    # Status message
    status_placeholder = st.empty()
    status_placeholder.info(st.session_state.status_message)

    st.divider()

    # Video display
    if st.session_state.current_video:
        st.subheader("Latest Generated Video")
        st.video(st.session_state.current_video)

        # Show detected emotions for this video
        if 'last_emotions' in st.session_state:
            st.subheader("Detected Emotions")
            cols = st.columns(len(st.session_state.last_emotions))
            for i, (emotion, count) in enumerate(st.session_state.last_emotions.items()):
                with cols[i]:
                    reward = REWARD_MAP.get(emotion, 0.0)
                    emoji = "😊" if reward > 0 else "😐" if reward == 0 else "😞"
                    st.metric(f"{emoji} {emotion}", f"{count}x")

        if 'last_reward' in st.session_state:
            st.metric("Computed Reward", f"{st.session_state.last_reward:+.3f}")

with col2:
    st.header("Live Webcam Feed")

    # Simple webcam display (for monitoring)
    st.info("📹 Webcam will activate during auto-learning")

    if st.session_state.auto_running:
        st.success("Webcam is detecting emotions...")

        # Show current emotion
        emotion_placeholder = st.empty()
        if st.session_state.current_emotion:
            emotion_placeholder.metric("Current Emotion", st.session_state.current_emotion)

    st.divider()

    st.header("Generation Info")

    if 'last_prompt' in st.session_state:
        st.subheader("Last Prompt")
        st.code(st.session_state.last_prompt, language=None)

    if 'last_tags' in st.session_state:
        st.subheader("Tags Used")
        for tag in st.session_state.last_tags:
            st.markdown(f"- `{tag}`")

    if 'last_mode' in st.session_state:
        mode_emoji = "🎲" if st.session_state.last_mode == "explore" else "🎯"
        st.info(f"{mode_emoji} Mode: **{st.session_state.last_mode.title()}**")

# Bottom section - detailed stats
st.divider()
st.header("📈 Detailed Tag Performance")

stats = preference_agent.get_tag_statistics()

if stats:
    import pandas as pd

    df = pd.DataFrame(stats)
    df = df.rename(columns={
        "tag": "Tag",
        "avg_reward": "Avg Reward",
        "count": "Times Used",
        "total_reward": "Total Reward"
    })

    df["Avg Reward"] = df["Avg Reward"].apply(lambda x: f"{x:.3f}")
    df["Total Reward"] = df["Total Reward"].apply(lambda x: f"{x:.3f}")

    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("No data yet - start the auto-learning loop!")

# Instructions
st.divider()
st.markdown("""
### 📖 How to Use Full Auto Mode:

1. **Connect your webcam** - Make sure it's working
2. **Choose your sport** and set the number of loops
3. **Click 'Start Auto Learning Loop'**
4. **Sit back and watch** - The AI will:
   - Generate a video based on current preferences
   - Show it to you
   - Watch your facial reactions via webcam
   - Learn which types of plays you enjoy
   - Generate the next video with improved prompts
   - Repeat!

5. **Watch the learning happen** - Check the tag performance table to see what the AI has learned about your preferences

**Tip:** Make sure you're visible to the webcam and in good lighting for best emotion detection!
""")

# Auto-execution logic (runs one iteration per page load)
if st.session_state.auto_running and 'current_loop' in st.session_state:
    if st.session_state.current_loop < st.session_state.target_loops:
        current = st.session_state.current_loop + 1
        total = st.session_state.target_loops
        watch_time = st.session_state.watch_duration

        # Generate video
        with st.spinner(f"🎬 Loop {current}/{total}: Generating video..."):
            prompt, tags, mode = prompt_generator.build_prompt(preference_agent)
            st.session_state.last_prompt = prompt
            st.session_state.last_tags = tags
            st.session_state.last_mode = mode

            try:
                video_path = video_generator.generate(prompt)
                st.session_state.current_video = video_path
                st.session_state.current_tags = tags
                st.session_state.generation_count += 1
                st.session_state.status_message = f"✅ Loop {current}/{total}: Video generated! Watch it above and show your reactions to the webcam."
            except Exception as e:
                st.session_state.status_message = f"❌ Error: {str(e)}"
                st.session_state.auto_running = False
                st.rerun()

        # Start emotion detection
        st.info(f"📹 Watching your reactions for {watch_time} seconds... Make sure you're visible to the webcam!")

        reaction_analyzer.clear_reactions()
        reaction_analyzer.start()
        start_time = time.time()

        # Wait for watch duration
        time.sleep(watch_time)

        # Stop and analyze
        reaction_analyzer.stop()
        reactions = reaction_analyzer.get_reactions_since(start_time)

        if reactions:
            avg_reward = reaction_analyzer.compute_reward(reactions)
            preference_agent.update_preferences(st.session_state.current_tags, avg_reward)

            # Get emotion breakdown
            emotion_counts = {}
            for r in reactions:
                e = r["emotion"]
                emotion_counts[e] = emotion_counts.get(e, 0) + 1

            st.session_state.last_emotions = emotion_counts
            st.session_state.last_reward = avg_reward
            st.session_state.status_message = f"✅ Loop {current}/{total} complete! Reward: {avg_reward:+.2f}"
        else:
            st.session_state.status_message = f"⚠️ Loop {current}/{total}: No emotions detected"

        # Increment loop counter
        st.session_state.current_loop += 1

        # Continue or finish
        time.sleep(2)
        st.rerun()
    else:
        # All loops complete
        st.session_state.status_message = f"🎉 Completed {st.session_state.target_loops} loops! Your AI is personalized."
        st.session_state.auto_running = False
        st.balloons()
        st.rerun()
