from tkinter import *
from tkinter import ttk, messagebox
from pathlib import Path
from PIL import Image, ImageTk


BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT_COLOR = "#222222"
BACKGROUND_FILE = Path(__file__).with_name("subject_selection.png")

def show_subject(window, selected_class, selected_section,
                 student_name, existing_cart=None):
    # Clear previous page
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)
    cart = [item.copy() for item in existing_cart] if existing_cart else []

    # Class-wise subject selection
    if selected_class in ["Class 6", "Class 7", "Class 8", "Class 9", "Class 10"]:
        subjects = ["English", "Tamil", "Social Science", "Science", "Mathematics",
            "Artificial Intelligence", "Physical Education (PET)",
            "Hindi", "Computer Science"]

    elif selected_class in ["Class 11", "Class 12"]:
        subjects = ["English", "Mathematics", "Computer Science", "Tamil",
            "Biology", "Physics", "Chemistry", "Artificial Intelligence",
            "Accountancy", "Economics", "Business Studies", "Data Science"]
    else:
        return

    # Background image
    if not BACKGROUND_FILE.exists():
        messagebox.showerror("Background Image Not Found",
            f"Please keep 'subject_selection.png' in the same folder as this file.\n\n{BACKGROUND_FILE}")
        return
    original_image = Image.open(BACKGROUND_FILE).convert("RGB")
    background_label = Label(window, bd=0, highlightthickness=0)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    def resize_background(event=None):
        width = max(window.winfo_width(), 1)
        height = max(window.winfo_height(), 1)
        resized = original_image.resize((width, height), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        background_label.configure(image=photo)
        background_label.image = photo
    window.bind("<Configure>", resize_background, add="+")

    # Center panel
    content_frame = Frame(window,bg="#FFF8E9",padx=35,pady=28,highlightbackground="#D6A64F",highlightthickness=2)
    content_frame.place(relx=0.5, rely=0.5, anchor="center")

    # Heading
    Label(content_frame,text=f"{selected_class} - Select Subject",font=("Arial", 20, "bold"),bg="#FFF8E9",fg=ACCENT
          ).pack(pady=(0, 25))

    # Subject dropdown
    subject_dropdown = ttk.Combobox(content_frame,values=subjects,font=("Arial", 13),state="readonly",width=27)
    subject_dropdown.set("Choose a subject")
    subject_dropdown.pack(pady=12)

    def continue_button():
        selected_subject = subject_dropdown.get()
        if selected_subject == "Choose a subject" or selected_subject == "":
            messagebox.showwarning("Warning", "Please select a subject")
            return
        from books import show_guides_page
        show_guides_page(window,selected_subject,student_name,selected_class,selected_section,cart)

    # Continue button
    Button(content_frame,text="CONTINUE",font=("Arial", 12, "bold"),bg=ACCENT,fg="white",
           activebackground="#8F1D27",activeforeground="white",width=18,relief="flat",
           cursor="hand2",command=continue_button).pack(pady=(18, 10))

    # Back button
    from book_selection import show_book_selection
    Button( content_frame,text="← Back",font=("Arial", 11),bg="#FFF8E9",fg=ACCENT,activebackground="#F3E8D2",relief="flat",
            cursor="hand2",
            command=lambda: show_book_selection(window, student_name, selected_class, selected_section, cart)).pack(pady=4)