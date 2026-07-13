import customtkinter as ctk
import cv2
import os
import sys

from PIL import Image
from PIL import ImageTk

from hand_tracking.hand_tracker import HandTracker
from tkinter import messagebox

def resource_path(relative_path):

    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class WelcomeWindow:

    def __init__(self):

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.app = ctk.CTk()

       # try:
       #     self.app.iconbitmap("assets/gesture_guide/app_icon.ico")
       # except:
       #     pass

        self.app.title("Virtual Mouse")

        window_width = 900
        window_height = 800

        screen_width = self.app.winfo_screenwidth()
        screen_height = self.app.winfo_screenheight()

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2 - 100

        # Prevent the window from appearing too high or too low
        y = max(20, y)

        self.app.geometry(
            f"{window_width}x{window_height}+{x}+{y}"
        )

        self.app.resizable(False, False)
        # Update window size before centering
        self.app.update_idletasks()

        window_width = 900
        window_height = 800

        screen_width = self.app.winfo_screenwidth()
        screen_height = self.app.winfo_screenheight()

        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2 - 100

        # Never allow negative position
        x = max(0, x)
        y = max(0, y)

        self.app.geometry(f"{window_width}x{window_height}+{x}+{y}")

        self.start_clicked = False

        self.current_page = 0
        self.pages = []

        # -----------------------
        # Camera Variables
        # -----------------------

        self.cap = None

        self.tracker = HandTracker()

        self.camera_running = False

        self.hand_verified = False

        self.create_pages()

        self.show_page(0)

        self.app.protocol(
            "WM_DELETE_WINDOW",
            self.close_window
        )

    def show_page(self, index):

        # Stop camera if leaving Camera Page
        if self.current_page == 3:
            self.stop_camera()

        for page in self.pages:
            page.pack_forget()

        self.pages[index].pack(
            fill="both",
            expand=True
        )

        self.current_page = index

        # Start camera when Camera Page opens
        if self.current_page == 3:
            self.start_camera()


    def next_page(self):

        if self.current_page < len(self.pages) - 1:
            self.show_page(self.current_page + 1)


    def previous_page(self):

        if self.current_page > 0:
            self.show_page(self.current_page - 1)

    def start_camera(self):

        if self.camera_running:
            return

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():

            self.camera_status.configure(
                text="🔴 Camera : Not Found"
            )

            return

        self.camera_running = True

        self.camera_status.configure(
            text="🟢 Camera : Connected"
        )

        self.update_camera()


    def stop_camera(self):

        self.camera_running = False

        if self.cap is not None:

            self.cap.release()

            self.cap = None

        self.camera_preview.configure(
            image=None,
            text="Camera Preview"
        )

        self.camera_status.configure(
            text="🔴 Camera : Stopped"
        )

    def start_virtual_mouse(self):

        self.stop_camera()

        self.start_btn.configure(
            state="disabled"
        )

        self.countdown = 3

        self.update_countdown()

    def update_countdown(self):

        if self.countdown > 0:

            self.countdown_label.configure(
                text=f"Starting in {self.countdown}..."
            )

            self.countdown -= 1

            self.app.after(
                1000,
                self.update_countdown
            )

        else:

            self.countdown_label.configure(
                text=""
            )

            self.loading_step = 0

            self.loading_messages = [

                "⏳ Preparing Virtual Mouse...",

                "📷 Initializing Camera...",

                "✋ Loading Gesture Detection...",

                "🖥️ Starting Controllers...",

                "🚀 Launching Virtual Mouse...",

                "Please wait a few seconds..."
            ]

            self.show_loading()

    def show_loading(self):

        if self.loading_step < len(self.loading_messages):

            self.ready_status.configure(
                text=self.loading_messages[self.loading_step],
                text_color="#4FC3F7"
            )

            self.loading_step += 1

            self.app.after(
                1000,
                self.show_loading
            )

        else:

            self.start_clicked = True

            self.app.destroy()

    def update_camera(self):

        if not self.camera_running:
            return

        success, frame = self.cap.read()

        if not success:

            self.app.after(
                10,
                self.update_camera
            )

            return

        # Mirror Image
        frame = cv2.flip(frame, 1)

        # Hand Detection
        frame, results = self.tracker.findHands(frame)

        # Draw Hand Landmarks
        frame = self.tracker.drawHands(
            frame,
            results
        )

        # Convert BGR → RGB
        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        image = Image.fromarray(frame)

        image = image.resize(
            (700, 400)
        )

        photo = ImageTk.PhotoImage(image)

        self.camera_preview.configure(
            image=photo,
            text=""
        )

        self.camera_preview.image = photo

        self.app.after(
            10,
            self.update_camera
        )

        # -------------------------
        # Hand Detection
        # -------------------------

        if results.multi_hand_landmarks:
            self.hand_verified = True

        if self.hand_verified:

            self.hand_status.configure(
                text="✅ Hand : Verified"
            )

            self.ready_status.configure(
                text="You're ready to start!"
            )

            self.start_btn.configure(
                state="normal"
            )

        else:

            self.hand_status.configure(
                text="🔴 Show your hand once"
            )

            self.ready_status.configure(
                text=""
            )

            self.start_btn.configure(
                state="disabled"
            )
    
    def close_window(self):

        if messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        ):

            self.stop_camera()

            self.app.destroy()

    def create_pages(self):

        # ===================================
        # PAGE 1 - WELCOME
        # ===================================

        page1 = ctk.CTkFrame(self.app)

        title = ctk.CTkLabel(
            page1,
            text="Virtual Mouse",
            font=("Segoe UI", 34, "bold")
        )

        title.pack(pady=(40, 20))

        subtitle = ctk.CTkLabel(
            page1,
            text="Control your computer using only hand gestures.",
            font=("Segoe UI", 18)
        )

        subtitle.pack()

        start_btn = ctk.CTkButton(
            page1,
            text="Next",
            width=180,
            height=45,
            command=self.next_page
        )

        start_btn.pack(pady=40)

        exit_btn = ctk.CTkButton(
            page1,
            text="Exit",
            width=180,
            height=45,
            fg_color="red",
            hover_color="#8B0000",
            command=self.app.destroy
        )

        exit_btn.pack()

        self.pages.append(page1)

        # ===================================
        # PAGE 2 - REQUIREMENTS
        # ===================================

        page2 = ctk.CTkFrame(self.app)

        title = ctk.CTkLabel(
            page2,
            text="Before You Start",
            font=("Segoe UI", 30, "bold")
        )
        title.pack(pady=(30, 20))

        requirements = [
            "✓ Sit 40–80 cm from the camera",
            "✓ Use good lighting",
            "✓ Keep one hand visible",
            "✓ Avoid a cluttered background",
            "✓ Position your hand inside the camera frame"
        ]

        for item in requirements:
            label = ctk.CTkLabel(
                page2,
                text=item,
                font=("Segoe UI", 18),
                anchor="w"
            )
            label.pack(anchor="w", padx=60, pady=8)

        button_frame = ctk.CTkFrame(page2, fg_color="transparent")
        button_frame.pack(pady=40)

        back_btn = ctk.CTkButton(
            button_frame,
            text="Back",
            width=150,
            command=self.previous_page
        )
        back_btn.pack(side="left", padx=20)

        next_btn = ctk.CTkButton(
            button_frame,
            text="Next",
            width=150,
            command=self.next_page
        )
        next_btn.pack(side="left", padx=20)

        self.pages.append(page2)
        # ===================================
        # PAGE 3 - GESTURE GUIDE
        # ===================================

        page3 = ctk.CTkFrame(self.app)

        title = ctk.CTkLabel(
            page3,
            text="Gesture Guide",
            font=("Segoe UI", 30, "bold")
        )
        title.pack(pady=(20,10))

        subtitle = ctk.CTkLabel(
            page3,
            text="Learn the supported hand gestures before starting.",
            font=("Segoe UI",16)
        )
        subtitle.pack()

        image = ctk.CTkImage(
            light_image=Image.open(
                resource_path("assets/gesture_guide/Guid.png")
            ),
            dark_image=Image.open(
                resource_path("assets/gesture_guide/Guid.png")
            ),
            size=(700,390)
        )

        image_label = ctk.CTkLabel(
            page3,
            image=image,
            text=""
        )

        image_label.pack(pady=15)

        button_frame = ctk.CTkFrame(
            page3,
            fg_color="transparent"
        )

        button_frame.pack(pady=10)

        back_btn = ctk.CTkButton(
            button_frame,
            text="Back",
            width=150,
            command=self.previous_page
        )

        back_btn.pack(side="left", padx=20)

        next_btn = ctk.CTkButton(
            button_frame,
            text="Next",
            width=150,
            command=self.next_page
        )

        next_btn.pack(side="left", padx=20)

        self.pages.append(page3)

        # ===================================
        # PAGE 4 - CAMERA CHECK
        # ===================================

        page4 = ctk.CTkFrame(self.app)

        title = ctk.CTkLabel(
            page4,
            text="Camera Check",
            font=("Segoe UI", 30, "bold")
        )

        title.pack(pady=(20, 10))

        subtitle = ctk.CTkLabel(
            page4,
            text="Make sure your camera is working before starting.",
            font=("Segoe UI", 16)
        )

        subtitle.pack()

        # Camera Preview Placeholder
        self.camera_preview = ctk.CTkLabel(
            page4,
            text="Camera Preview",
            width=700,
            height=400,
            fg_color="#202020",
            corner_radius=10
        )

        self.camera_preview.pack(
            pady=20,
            padx=20
        )

        # Camera Status
        self.camera_status = ctk.CTkLabel(
            page4,
            text="🔴 Camera : Not Started",
            font=("Segoe UI", 18)
        )

        self.camera_status.pack()

        # Hand Status
        self.hand_status = ctk.CTkLabel(
            page4,
            text="🔴 Hand : Not Detected",
            font=("Segoe UI", 18)
        )

        self.hand_status.pack(pady=10)

        self.ready_status = ctk.CTkLabel(
            page4,
            text="",
            font=("Segoe UI", 16),
            text_color="green"
        )

        self.ready_status.pack(pady=(0, 15))

        self.countdown_label = ctk.CTkLabel(
            page4,
            text="",
            font=("Segoe UI", 28, "bold"),
            text_color="#00FF66"
        )

        self.countdown_label.pack(pady=(0, 20))

        button_frame = ctk.CTkFrame(
            page4,
            fg_color="transparent"
        )

        button_frame.pack(pady=25)

        back_btn = ctk.CTkButton(
            button_frame,
            text="Back",
            width=150,
            command=self.previous_page
        )

        back_btn.pack(side="left", padx=20)

        self.start_btn = ctk.CTkButton(
            button_frame,
            text="Start",
            width=150,
            state="disabled",
            command=self.start_virtual_mouse
        )

        self.start_btn.pack(side="left", padx=20)

        self.pages.append(page4)

    def start(self):

        self.start_clicked = True
        self.app.destroy()

    def show(self):

        self.app.mainloop()

        return self.start_clicked