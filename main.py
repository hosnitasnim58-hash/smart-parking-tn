import tkinter as tk


class SmartParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Parking TN")
        self.root.geometry("1000x650")

        title_label = tk.Label(
            self.root,
            text="Smart Parking TN - Clean Start",
            font=("Arial", 16, "bold"),
            pady=20,
        )
        title_label.pack()


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartParkingApp(root)
    root.mainloop()
