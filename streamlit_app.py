"""
Streamlit Web Interface for AI Sports Video Generator
Run with: streamlit run streamlit_app.py
"""

import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Suppress TensorFlow warnings
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN

# Import TensorFlow BEFORE streamlit/pyarrow to avoid mutex lock conflict on macOS ARM
import tensorflow as tf
del tf

import streamlit as st
import time
from pathlib import Path

from src.preference_agent import PreferenceAgent
from src.prompt_generator import PromptGenerator
from src.video_generator import VideoGenerator

# Page config MUST be first (after imports)
st.set_page_config(
    page_title="AI Sports Video Generator",
    page_icon="🏀",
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

# Get from session state
preference_agent = st.session_state.preference_agent
prompt_generator = st.session_state.prompt_generator
video_generator = st.session_state.video_generator

# Title
st.title("🏀 AI Sports Video Generator")
st.markdown("*Reaction-based learning system that adapts to your preferences*")

# Show status info
if st.session_state.generation_count == 0:
    st.info("👋 Welcome! Click **'Generate New Video'** in the sidebar to start. The system will SSH to your GPU machine, generate a video, and transfer it back.")

# Sidebar controls
with st.sidebar:
    st.header("⚙️ Controls")

    # Sport selection
    sport = st.selectbox(
        "Sport",
        ["basketball", "football", "soccer"],
        index=["basketball", "football", "soccer"].index(st.session_state.current_sport)
    )

    if sport != st.session_state.current_sport:
        st.session_state.current_sport = sport
        prompt_generator.set_sport(sport)

    st.divider()

    # Generation button
    def generate_clicked():
        # Generate prompt
        prompt, tags, mode = prompt_generator.build_prompt(preference_agent)

        # Store for display
        st.session_state.last_prompt = prompt
        st.session_state.last_tags = tags
        st.session_state.last_mode = mode

        try:
            # Generate video
            video_path = video_generator.generate(prompt)

            st.session_state.current_video = video_path
            st.session_state.current_tags = tags
            st.session_state.generation_count += 1
            st.success(f"✅ Video generated successfully!")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

    if st.button("🎬 Generate New Video", type="primary", use_container_width=True):
        generate_clicked()

    st.divider()

    # Debug info
    with st.expander("🔍 Connection Info"):
        from src.config import SSH_SETTINGS
        st.code(f"""SSH Host: {SSH_SETTINGS['host']}
Remote Dir: {SSH_SETTINGS['remote_dir']}
Timeout: {SSH_SETTINGS['generation_timeout']}s

Status: Check terminal for detailed logs
""")

    # Stats
    st.divider()
    st.header("📊 Statistics")

    summary = preference_agent.get_summary()

    if summary != "No generations yet":
        st.metric("Total Generations", summary["total_generations"])
        st.metric("Average Reward", f"{summary['average_reward']:.3f}")
        st.metric("Unique Tags", summary["unique_tags_tried"])

        if summary["top_tags"]:
            st.markdown("**Top Tags:**")
            for tag in summary["top_tags"][:5]:
                st.markdown(f"- {tag}")
    else:
        st.info("No generations yet")

    st.divider()

    # Reset button
    if st.button("🔄 Reset Learning", use_container_width=True):
        preference_agent.reset()
        st.session_state.generation_count = 0
        st.success("Learning data reset!")
        st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Video Player")

    if st.session_state.current_video:
        video_file = open(st.session_state.current_video, 'rb')
        video_bytes = video_file.read()
        st.video(video_bytes)

        # Reaction input
        st.subheader("How did you feel about this video?")

        col_a, col_b, col_c = st.columns(3)

        def record_reaction(emotion, reward):
            if 'current_tags' in st.session_state:
                preference_agent.update_preferences(st.session_state.current_tags, reward)
                st.success(f"Reaction recorded: {emotion} ({reward:+.1f})")
                time.sleep(0.5)
                st.rerun()

        with col_a:
            if st.button("😊 Loved it!", use_container_width=True):
                record_reaction("happy", 1.0)

        with col_b:
            if st.button("😐 Okay", use_container_width=True):
                record_reaction("neutral", 0.0)

        with col_c:
            if st.button("😞 Disliked", use_container_width=True):
                record_reaction("sad", -0.5)

    else:
        st.info("Click 'Generate New Video' to start!")

with col2:
    st.header("Generation Info")

    if 'last_prompt' in st.session_state:
        st.subheader("Prompt")
        st.text_area(
            "Last generated prompt",
            st.session_state.last_prompt,
            height=100,
            disabled=True,
            label_visibility="collapsed"
        )

    if 'last_tags' in st.session_state:
        st.subheader("Tags Used")
        for tag in st.session_state.last_tags:
            st.markdown(f"- {tag}")

    if 'last_mode' in st.session_state:
        mode_emoji = "🎲" if st.session_state.last_mode == "explore" else "🎯"
        st.info(f"{mode_emoji} Mode: {st.session_state.last_mode.title()}")

# Detailed stats table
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

    # Format numbers
    df["Avg Reward"] = df["Avg Reward"].apply(lambda x: f"{x:.3f}")
    df["Total Reward"] = df["Total Reward"].apply(lambda x: f"{x:.3f}")

    st.dataframe(df, use_container_width=True, hide_index=True)
else:
    st.info("Generate some videos to see tag performance data")
