#!/usr/bin/env python3
"""
Quick test script to generate a single video
Use this to verify your SSH setup works before running the full app
"""

import sys
from video_generator import VideoGenerator


def main():
    print("=" * 60)
    print("Single Video Generation Test")
    print("=" * 60)
    print()

    # Get prompt from command line or use default
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    else:
        prompt = "basketball player making an epic slam dunk, cinematic, slow motion"

    print(f"Prompt: {prompt}")
    print()

    # Initialize generator
    generator = VideoGenerator()

    try:
        # Generate video
        video_path = generator.generate(prompt)

        print()
        print("=" * 60)
        print("✅ Success!")
        print(f"Video saved to: {video_path}")
        print()
        print("You can now:")
        print("  - Open the video to verify it looks good")
        print("  - Run the full app: streamlit run streamlit_app.py")
        print("  - Or: python main.py --sport basketball")
        print("=" * 60)

    except Exception as e:
        print()
        print("=" * 60)
        print(f"❌ Error: {e}")
        print()
        print("Troubleshooting steps:")
        print("  1. Run: python test_connection.py")
        print("  2. Check SETUP.md for common issues")
        print("  3. Verify you can manually SSH and run test.py")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()
