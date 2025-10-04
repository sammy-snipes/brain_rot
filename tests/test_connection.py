#!/usr/bin/env python3
"""
Test script to verify SSH connection and remote setup
Run this before using the main application
"""

from video_generator import VideoGenerator
from config import SSH_SETTINGS


def main():
    print("=" * 60)
    print("SSH Video Generator - Connection Test")
    print("=" * 60)
    print()

    print("Configuration:")
    print(f"  SSH Host: {SSH_SETTINGS['host']}")
    print(f"  Remote Dir: {SSH_SETTINGS['remote_dir']}")
    print()

    # Initialize the generator (uses config by default)
    generator = VideoGenerator()

    print()

    # Test the connection
    success = generator.test_connection()

    print()
    print("=" * 60)

    if success:
        print("✅ Setup verified! You're ready to generate videos.")
        print()
        print("Next steps:")
        print("  1. Run: streamlit run streamlit_app.py")
        print("  2. Or: python main.py --sport basketball --num-generations 5")
    else:
        print("❌ Setup incomplete. Please fix the issues above.")
        print()
        print("Common fixes:")
        print("  - Ensure SSH key authentication is set up for 'nixos'")
        print("  - Verify the remote directory path is correct")
        print("  - Check that prompt.py and test.py exist in the remote directory")

    print("=" * 60)


if __name__ == "__main__":
    main()
