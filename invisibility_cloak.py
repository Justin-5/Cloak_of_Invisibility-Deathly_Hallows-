import cv2
import numpy as np
import time

# --- 1. SETUP ---

# Start video capture from the default webcam
cap = cv2.VideoCapture(0)

# Allow the camera to warm up and adjust to the light
print("Get ready! Capturing background in 3 seconds...")
time.sleep(3)

# --- 2. CAPTURE THE STATIC BACKGROUND ---

# Capture a few frames to get a stable background image
for i in range(30):
    ret, background = cap.read()

if not ret:
    print("Error: Could not read from camera.")
    exit()

print("Background captured! You can now bring in the cloak.")

# --- 3. MAIN LOOP TO PROCESS VIDEO ---

while cap.isOpened():
    # Read a frame from the webcam
    ret, frame = cap.read()
    if not ret:
        break

    # --- 4. COLOR DETECTION AND MASKING ---

    # Convert the frame from BGR to HSV color space for better color detection
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Define the HSV range for the color RED (the cloak)
    # Note: Red wraps around the hue scale, so we need two ranges
    # Lower range for red
    lower_red = np.array([0, 120, 70])
    upper_red = np.array([10, 255, 255])
    mask1 = cv2.inRange(hsv, lower_red, upper_red)

    # Upper range for red
    lower_red = np.array([170, 120, 70])
    upper_red = np.array([180, 255, 255])
    mask2 = cv2.inRange(hsv, lower_red, upper_red)

    # Combine the two masks to get the final mask for red
    mask = mask1 + mask2

    # --- 5. REFINE THE MASK ---

    # Use morphological operations to remove noise and improve the mask
    # 'Opening' removes small white noise
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones(
        (3, 3), np.uint8), iterations=2)
    # 'Dilation' slightly expands the detected region to fill in gaps
    mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE,
                            np.ones((3, 3), np.uint8), iterations=1)

    # --- 6. CREATE THE INVISIBILITY EFFECT ---

    # Create an inverse mask to select the part of the frame that is NOT the cloak
    mask_inv = cv2.bitwise_not(mask)

    # Segment out the cloak color from the frame using the main mask
    # This will show the background where the cloak is
    res1 = cv2.bitwise_and(background, background, mask=mask)

    # Segment out the part of the image that is not the cloak
    res2 = cv2.bitwise_and(frame, frame, mask=mask_inv)

    # Add the two results to generate the final output
    final_output = cv2.addWeighted(res1, 1, res2, 1, 0)

    # --- 7. DISPLAY THE OUTPUT ---

    cv2.imshow("Invisibility Cloak", final_output)

    # Break the loop when the 'q' key is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- 8. CLEANUP ---
cap.release()
cv2.destroyAllWindows()
