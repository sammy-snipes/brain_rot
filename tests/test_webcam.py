"""
Test webcam and emotion detection
"""
import cv2
from deepface import DeepFace
import time

print("Testing webcam access...")

# Try to open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("❌ ERROR: Could not open webcam!")
    print("Possible issues:")
    print("1. Camera permission not granted")
    print("2. Another app is using the camera")
    print("3. Wrong camera index (try 1 instead of 0)")
    exit(1)

print("✅ Webcam opened successfully!")

# Capture a frame
ret, frame = camera.read()

if not ret:
    print("❌ ERROR: Could not read frame from camera")
    camera.release()
    exit(1)

print(f"✅ Frame captured! Shape: {frame.shape}")

# Show the frame dimensions
print(f"Frame width: {frame.shape[1]}, height: {frame.shape[0]}")

# Try emotion detection
print("\n🧠 Testing emotion detection...")
print("Make a happy face!")
time.sleep(2)

try:
    result = DeepFace.analyze(
        frame,
        actions=['emotion'],
        enforce_detection=False,
        silent=True
    )

    if isinstance(result, list):
        result = result[0]

    emotion = result['dominant_emotion']
    emotion_scores = result['emotion']

    print(f"\n✅ Emotion detected: {emotion}")
    print("\nAll emotion scores:")
    for e, score in emotion_scores.items():
        print(f"  {e}: {score:.2f}%")

except Exception as e:
    print(f"\n❌ ERROR during emotion detection: {e}")

camera.release()
print("\n✅ Test complete!")
