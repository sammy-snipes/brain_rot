"""
Test all available camera indices
"""
import cv2

print("Scanning for available cameras...\n")

for i in range(5):
    print(f"Testing camera index {i}...")
    camera = cv2.VideoCapture(i)

    if camera.isOpened():
        print(f"  ✅ Camera {i} opened")

        # Try to read a frame
        ret, frame = camera.read()

        if ret:
            print(f"  ✅ Successfully read frame! Shape: {frame.shape}")
            print(f"  → This camera works! Use index {i}")
        else:
            print(f"  ❌ Opened but could not read frame")

        camera.release()
    else:
        print(f"  ❌ Camera {i} not available")

    print()

print("\n💡 Tip: If no cameras work:")
print("1. Grant camera permission in System Settings > Privacy & Security > Camera")
print("2. Make sure no other app is using the camera")
print("3. Try restarting Terminal/VSCode")
