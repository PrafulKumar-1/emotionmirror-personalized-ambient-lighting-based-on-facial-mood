import cv2
import numpy as np
import tensorflow as tf
import time

# Load pre-trained face detection and emotion recognition models
try:
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    emotion_model = tf.keras.models.Sequential([
        tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(48, 48, 1)),
        tf.keras.layers.MaxPooling2D((2, 2)),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D((2, 2)),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dense(7, activation='softmax')  # 7 emotions: angry, disgust, fear, happy, sad, surprise, neutral
    ])
    emotion_model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

    # Load weights (replace with your actual model weights file)
    # For demonstration, we initialize with random weights.  A real application
    # needs a trained model.
    emotion_model.build((None, 48, 48, 1)) # Build the model before loading weights
    emotion_model.set_weights([np.random.randn(*w.shape) for w in emotion_model.get_weights()])  # Initialize with random weights

    emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']

except Exception as e:
    print(f"Error loading models: {e}.  Ensure OpenCV and TensorFlow are installed and the model files are available.")
    face_cascade = None
    emotion_model = None
    emotion_labels = []

def adjust_lighting(emotion):
    """Simulates adjusting ambient lighting based on detected emotion."""
    if emotion == 'happy':
        print("Adjusting lights to a warm, bright yellow.")
    elif emotion == 'sad':
        print("Adjusting lights to a cool, dim blue.")
    elif emotion == 'angry':
        print("Adjusting lights to a deep, calming green.")
    else:
        print("Adjusting lights to a neutral white.")

def process_frame(frame):
    """Detects faces, predicts emotion, and adjusts lighting."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))

    for (x, y, w, h) in faces:
        face_roi = gray[y:y+h, x:x+w]
        try:
            resized_face = cv2.resize(face_roi, (48, 48))
            normalized_face = resized_face / 255.0
            reshaped_face = normalized_face.reshape(1, 48, 48, 1)
            prediction = emotion_model.predict(reshaped_face)
            emotion_index = np.argmax(prediction)
            emotion = emotion_labels[emotion_index]
            print(f"Detected emotion: {emotion}")
            adjust_lighting(emotion)

            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, emotion, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        except Exception as e:
            print(f"Error processing face: {e}")

    return frame

# Main loop (using a static image for demonstration)
# Replace 'image.jpg' with a path to an actual image or webcam feed
try:
    # Create a dummy image for testing
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    frame[:] = (200, 200, 200) # Light gray background

    if face_cascade is not None and emotion_model is not None:
        processed_frame = process_frame(frame)
        cv2.imshow('Emotion Mirror', processed_frame)
        cv2.waitKey(0) # Wait indefinitely until a key is pressed
        cv2.destroyAllWindows()
    else:
        print("Face detection or emotion recognition models not loaded. Check error messages above.")

except Exception as e:
    print(f"Error in main loop: {e}")
finally:
    cv2.destroyAllWindows()