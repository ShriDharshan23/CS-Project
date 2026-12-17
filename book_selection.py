
from tkinter import *
from subject_selection import show_subject
from story_book import show_storybooks
from PIL import Image, ImageTk
from pathlib import Path

BG = "#24143B"
BG_IMAGE = Path(__file__).parent / "book_selection.png"

def show_book_selection(window, selected_class, selected_section,student_name, existing_cart=None):
    # Clear previous page
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)
    # Check image file
    if not BG_IMAGE.exists():
        print("BACKGROUND IMAGE NOT FOUND:", BG_IMAGE)
        return
    # Load image
    original_image = Image.open(BG_IMAGE)

    # Background label
    background_label = Label(window, bd=0)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    def resize_background(event=None):
        width = window.winfo_width()
        height = window.winfo_height()
        if width <= 1 or height <= 1:
            return
        resized = original_image.resize((width, height),Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        background_label.configure(image=photo)
        background_label.image = photo

    # Resize background with window
    window.bind("<Configure>", resize_background)
    window.update_idletasks()
    resize_background()

    # Main frame
    main_frame = Frame(window, bg=BG)
    main_frame.place(relx=0.5, rely=0.5, anchor="center")

    # Heading
    Label(main_frame,text="Choose Your Book Type",bg=BG,fg="#FFD700",font=("Arial", 25, "bold")).pack(pady=25)

    # Welcome
    Label(main_frame,text=f"Welcome, {student_name}  |  {selected_class} - Section {selected_section}",
          bg=BG,fg="white",font=("Arial", 15, "bold")).pack(pady=10)
    Label(main_frame,text="What would you like to read?",bg=BG,fg="white",font=("Arial", 19, "bold")).pack(pady=20)

    # Buttons
    frame = Frame(main_frame, bg=BG)
    frame.pack(pady=35)

    Button(frame,text="STORY BOOK",font=("Arial", 16, "bold"),bg="#F2D8D8",fg="#8B1E2D",width=20,height=4,cursor="hand2",
           command=lambda: show_storybooks(window, selected_class, selected_section,student_name, existing_cart)
           ).grid(row=0, column=0, padx=25)
    Button(frame,text="GUIDE",font=("Arial", 16, "bold"),bg="#DCE9F5",fg="#173D70",width=20,height=4,cursor="hand2",
           command=lambda: show_subject(window, selected_class, selected_section,student_name, existing_cart)
           ).grid(row=0, column=1, padx=25)