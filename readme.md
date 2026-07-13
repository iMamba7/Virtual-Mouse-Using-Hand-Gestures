# 🖱️ AI Virtual Mouse

An AI-powered Virtual Mouse built using **Python**, **OpenCV**, and **MediaPipe** that allows users to control their computer using hand gestures without touching a physical mouse.

The application tracks hand landmarks in real time and converts specific gestures into mouse and system control actions such as clicking, scrolling, volume control, brightness control, and opening the Windows Snipping Tool.

---

# ✨ Features

- 🖱️ Cursor Movement
- 👆 Left Click
- ✊ Right Click
- 📜 Vertical Scrolling
- 🔊 Volume Control
- ☀️ Brightness Control
- ✂️ Windows Snipping Tool
- 🎯 Gesture Confirmation System
- 📷 Real-Time Hand Tracking
- ⚡ FPS Display

---

# 🎮 Gesture Controls

| Gesture | Action |
|---------|--------|
| ☝️ Index Finger | Move Cursor |
| 🤏 Thumb + Index Pinch | Left Click |
| ✊ Fist | Right Click |
| ✌️ Index + Middle Finger | Scroll |
| 🤟 Index + Middle + Ring Finger | Volume Control |
| 🖐 Four Fingers | Brightness Control |
| 🤙 Thumb + Pinky Finger | Open Windows Snipping Tool |

---

# 🛠️ Technologies Used

- Python
- OpenCV
- MediaPipe
- PyAutoGUI
- PyWin32
- Screen Brightness Control
- NumPy

---

# 📂 Project Structure

```
AI-Virtual-Mouse/
│
├── controller/
│   ├── mouse_controller.py
│   ├── volume_controller.py
│   ├── brightness_controller.py
│   └── screenshot_controller.py
│
├── gestures/
│   └── gesture_detector.py
│
├── hand_tracking/
│   └── hand_tracker.py
│
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

---

# ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/AI-Virtual-Mouse.git
```

### 2. Navigate to the Project

```bash
cd AI-Virtual-Mouse
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python main.py
```

---

# 📦 Required Libraries

```
opencv-python
mediapipe
numpy
pyautogui
pywin32
screen-brightness-control
keyboard
```

---

# 💡 How It Works

1. Captures live video from the webcam.
2. Detects the user's hand using MediaPipe.
3. Extracts 21 hand landmarks.
4. Determines which fingers are open or closed.
5. Recognizes predefined gestures.
6. Executes the corresponding system action.

---

# 📸 Screenshots

> Add screenshots of your application here.

Example:

- Main Interface
- Cursor Control
- Volume Control
- Brightness Control
- Snipping Tool Countdown

---

# 🚀 Future Improvements

- Multi-hand support
- Custom gesture creation
- Gesture recording
- Voice commands
- Cross-platform support
- Gesture analytics

---

# 👨‍💻 Author

**Dhruv Nesadiya**

---

# 📄 License

This project is licensed under the MIT License.

---

# ⭐ If you like this project

Give it a ⭐ on GitHub if you found it useful!