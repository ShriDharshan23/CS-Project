
from tkinter import *
from pathlib import Path
from PIL import Image, ImageTk

def show_thank_you(window):
    # Clear previous screen
    for widget in window.winfo_children():
        widget.destroy()
    # Maximize application window
    window.state("zoomed")
    window.configure(bg="black")

    # Load Thank You image
    image_path = Path(__file__).with_name("thank_you.png")
    original_image = Image.open(image_path)

    # Image label fills entire window
    image_label = Label(window, bg="black", bd=0)
    image_label.place(x=0, y=0, relwidth=1, relheight=1)

    def resize_image(event):
        if event.width <= 1 or event.height <= 1:
            return
        resized = original_image.resize((event.width, event.height),Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        image_label.config(image=photo)
        image_label.image = photo

    # Resize whenever window size changes
    window.bind("<Configure>", resize_image)
    window.update_idletasks()

    # Initial image display
    resize_image(type("Event", (), {"width": window.winfo_width(),"height": window.winfo_height()})())