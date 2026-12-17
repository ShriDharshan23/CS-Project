
from tkinter import *
from tkinter import ttk
from PIL import Image, ImageTk
import os

BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT = "#FFFFFF"
def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()

def show_librarian_dashboard(window):
    clear_page(window)
    # Background image
    image_path = os.path.join(
        os.path.dirname(__file__),
        "librarian_dashboard.png"
    )
    original_image = Image.open(image_path)
    bg_label = Label(window)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    def resize_background(event=None):
        if event and event.widget != window:
            return
        width = window.winfo_width()
        height = window.winfo_height()
        if width > 1 and height > 1:
            resized = original_image.resize((width, height),Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(resized)
            bg_label.config(image=photo)
            bg_label.image = photo
    window.bind("<Configure>", resize_background)

    # Heading
    Label(window,text="Qnickway",font=("Arial", 26, "bold"),fg="#FFD27F",bg="#101735").pack(pady=(45, 5))
    Label(window,text="Library Management",font=("Arial", 21, "bold"),fg="white",bg="#101735").pack(pady=10)
    Label(window,text="Choose an option to continue",font=("Arial", 11),fg="#E5D9FF",bg="#101735").pack(pady=5)

    # Options frame
    options_frame = Frame(window, bg="#101735")
    options_frame.pack(pady=45)

    # Add Books function
    def open_add_books():
        from add_books import show_add_books
        show_add_books(window)

    # Verify Token function
    def open_verify_token():
        from token_verification import show_token_verification
        show_token_verification(window)

    # Add Books card
    add_frame = Frame(options_frame,bg="#FCEBEC",width=260,height=190,highlightbackground=ACCENT,highlightthickness=2)
    add_frame.grid(row=0, column=0, padx=20)
    add_frame.pack_propagate(False)
    Label(add_frame,text="📚",font=("Arial", 35),bg="#FCEBEC").pack(pady=(20, 5))
    Label(add_frame,text="Add Books",font=("Arial", 16, "bold"),fg=TEXT if False else "#222222",bg="#FCEBEC").pack(pady=5)
    Button(add_frame,text="Open",font=("Arial", 11, "bold"),bg=ACCENT,fg="white",
           width=15,relief="flat",cursor="hand2",command=open_add_books).pack(pady=10)

    # Verify Token card
    verify_frame = Frame(options_frame,bg="#FCEBEC",width=260,height=190,highlightbackground=ACCENT,highlightthickness=2)
    verify_frame.grid(row=0, column=1, padx=20)
    verify_frame.pack_propagate(False)
    Label(verify_frame,text="🎫",font=("Arial", 35),bg="#FCEBEC").pack(pady=(20, 5))
    Label(verify_frame,text="Verify Token",font=("Arial", 16, "bold"),fg="#222222",bg="#FCEBEC").pack(pady=5)
    Button(verify_frame,text="Open",font=("Arial", 11, "bold"),bg=ACCENT,fg="white",width=15,relief="flat",cursor="hand2",
           command=open_verify_token).pack(pady=10)

    # Logout function
    def logout():
        window.unbind("<Configure>")
        clear_page(window)
        from role_selection import show_role_selection
        show_role_selection(window)
    Button(window,text="Logout",font=("Arial", 11, "bold"),bg="white",fg=ACCENT,relief="flat",cursor="hand2",
           command=logout).pack(pady=15)

    # Display background initially
    window.after(100, resize_background)