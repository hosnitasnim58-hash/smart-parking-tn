from tkinter import filedialog, messagebox, ttk
import tkinter as tk
import cv2
from PIL import Image, ImageTk

from parking_manager import ParkingManager
from plate_detector import detect_car_and_plate


class SmartParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Parking TN")
        self.root.geometry("1150x700")

        self.manager = ParkingManager()
        self.cap = None
        self.camera_running = False
        self.current_frame = None
        self.photo_image = None

        self.build_ui()
        self.refresh_records_table()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def build_ui(self):
        header_label = tk.Label(
            self.root,
            text="Smart Parking TN - Pointage Intelligent",
            font=("Arial", 16, "bold"),
            pady=10,
        )
        header_label.pack()

        main_frame = tk.Frame(self.root, padx=10, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.video_label = tk.Label(
            left_frame,
            text="Camera / Image Preview",
            bg="#1e1e1e",
            fg="#ffffff",
            font=("Arial", 12),
            width=64,
            height=22,
        )
        self.video_label.pack(fill=tk.BOTH, expand=True)

        camera_controls = tk.Frame(left_frame, pady=8)
        camera_controls.pack(fill=tk.X)

        tk.Button(
            camera_controls,
            text="Open Camera",
            command=self.start_camera,
            width=14,
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            camera_controls,
            text="Stop Camera",
            command=self.stop_camera,
            width=14,
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            camera_controls,
            text="Capture & Detect",
            command=self.capture_and_detect,
            width=16,
        ).pack(side=tk.LEFT, padx=3)

        tk.Button(
            camera_controls,
            text="Select Image",
            command=self.select_image,
            width=14,
        ).pack(side=tk.LEFT, padx=3)

        right_frame = tk.Frame(main_frame, width=420)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        plate_box = tk.LabelFrame(
            right_frame, text="Detected Plate & Pointage", padx=10, pady=10
        )
        plate_box.pack(fill=tk.X, pady=(0, 10))

        tk.Label(plate_box, text="Plate Number:", font=("Arial", 10, "bold")).pack(
            anchor=tk.W
        )

        self.plate_var = tk.StringVar()
        plate_entry = tk.Entry(
            plate_box, textvariable=self.plate_var, font=("Arial", 13), width=25
        )
        plate_entry.pack(fill=tk.X, pady=5)

        action_buttons = tk.Frame(plate_box, pady=4)
        action_buttons.pack(fill=tk.X)

        tk.Button(
            action_buttons,
            text="Register Entry",
            command=self.handle_entry,
            bg="#2e7d32",
            fg="#ffffff",
            font=("Arial", 10, "bold"),
            width=16,
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            action_buttons,
            text="Register Exit",
            command=self.handle_exit,
            bg="#c62828",
            fg="#ffffff",
            font=("Arial", 10, "bold"),
            width=16,
        ).pack(side=tk.LEFT)

        self.status_label = tk.Label(
            plate_box,
            text="Ready",
            fg="#1565c0",
            font=("Arial", 10),
            wraplength=380,
            justify=tk.LEFT,
        )
        self.status_label.pack(anchor=tk.W, pady=(6, 0))

        table_box = tk.LabelFrame(
            right_frame, text="Parking Records", padx=8, pady=8
        )
        table_box.pack(fill=tk.BOTH, expand=True)

        columns = ("plate", "entry_time", "exit_time", "duration", "status")
        self.tree = ttk.Treeview(table_box, columns=columns, show="headings", height=14)

        headings = {
            "plate": "Plate",
            "entry_time": "Entry",
            "exit_time": "Exit",
            "duration": "Duration",
            "status": "Status",
        }
        widths = {
            "plate": 95,
            "entry_time": 125,
            "exit_time": 125,
            "duration": 95,
            "status": 65,
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor=tk.CENTER)

        scrollbar = ttk.Scrollbar(
            table_box, orient=tk.VERTICAL, command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def start_camera(self):
        if self.camera_running:
            return
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Camera Error", "Unable to open camera.")
            self.cap = None
            return
        self.camera_running = True
        self.status_label.config(text="Camera opened.")
        self.update_camera_feed()

    def stop_camera(self):
        self.camera_running = False
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self.status_label.config(text="Camera stopped.")

    def update_camera_feed(self):
        if not self.camera_running or self.cap is None:
            return
        ret, frame = self.cap.read()
        if ret and frame is not None:
            self.current_frame = frame
            self.display_frame(frame)
        self.root.after(30, self.update_camera_feed)

    def display_frame(self, bgr_frame):
        rgb_frame = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_frame)
        pil_img = pil_img.resize((640, 420), Image.Resampling.LANCZOS)
        self.photo_image = ImageTk.PhotoImage(pil_img)
        self.video_label.configure(image=self.photo_image, text="")

    def capture_and_detect(self):
        if self.current_frame is None:
            messagebox.showwarning(
                "No Frame", "Please open the camera or select an image first."
            )
            return
        self.run_detection(self.current_frame)

    def select_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Car Image",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp"),
                ("All Files", "."),
            ],
        )
        if not file_path:
            return
        frame = cv2.imread(file_path)
        if frame is None:
            messagebox.showerror("Image Error", "Failed to read the selected image.")
            return
        self.stop_camera()
        self.current_frame = frame
        self.run_detection(frame)

    def run_detection(self, frame):
        result = detect_car_and_plate(frame)
        if not result.get("car_detected"):
            self.status_label.config(text="No car detected.")
            return

        annotated = result.get("annotated_frame")
        if annotated is not None:
            self.display_frame(annotated)

        detected_plate = result.get("plate_text", "")
        if detected_plate:
            self.plate_var.set(detected_plate)
            self.status_label.config(
                text=f"Car & plate detected: {detected_plate}"
            )
        else:
            self.status_label.config(
                text="Car detected. Enter or verify plate number manually if needed."
            )

    def handle_entry(self):
        plate = self.plate_var.get()
        success, message = self.manager.register_entry(plate)
        self.status_label.config(text=message)
        self.refresh_records_table()
        if not success:
            messagebox.showwarning("Entry Notice", message)

    def handle_exit(self):
        plate = self.plate_var.get()
        success, message = self.manager.register_exit(plate)
        self.status_label.config(text=message)
        self.refresh_records_table()
        if not success:
            messagebox.showwarning("Exit Notice", message)

    def refresh_records_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for rec in self.manager.get_all_records():
            self.tree.insert(
                "",
                tk.END,
                values=(
                    rec.get("plate", ""),
                    rec.get("entry_time", ""),
                    rec.get("exit_time", ""),
                    rec.get("duration", ""),
                    rec.get("status", ""),
                ),
            )

    def on_close(self):
        self.stop_camera()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkingApp(root)
    root.mainloop()