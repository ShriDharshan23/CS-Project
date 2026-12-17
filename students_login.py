
from tkinter import *
from tkinter import ttk, messagebox
from book_selection import show_book_selection
from PIL import Image, ImageTk, ImageOps
from pathlib import Path

BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT_COLOR = "#222222"
# Background image
BACKGROUND_IMAGE = Path(__file__).with_name("student_login.png")

def show_student_login(window):
    # Clear previous page
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)
    # Load background image
    original_image = Image.open(BACKGROUND_IMAGE)
    # Background label
    background_label = Label(window, bd=0)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)

    # Resize background whenever window size changes
    def resize_background(event=None):
        width = window.winfo_width()
        height = window.winfo_height()
        if width < 2 or height < 2:
            return
        resized_image = ImageOps.fit(original_image,(width, height),method=Image.Resampling.LANCZOS)
        window.bg_image = ImageTk.PhotoImage(resized_image)
        background_label.config(image=window.bg_image)
    window.bind("<Configure>", resize_background)

    # Main frame
    main_frame = Frame(window, bg=BG)
    main_frame.place(relx=0.5, rely=0.58, anchor="center")

    # Center frame
    content_frame = Frame(main_frame, bg="white")
    content_frame.pack()

    # Description
    description_label = Label(content_frame,text="Enter your details to continue",font=("Arial", 13),bg="white",fg="gray")
    description_label.pack(pady=(0, 20))

    # Class
    class_label = Label(content_frame,text="Class",font=("Arial", 14, "bold"),bg="white",fg=TEXT_COLOR,anchor="w")
    class_label.pack(fill="x", padx=30, pady=(5, 5))
    class_dropdown = ttk.Combobox(content_frame,
                                  values=["Class 6", "Class 7", "Class 8","Class 9", "Class 10", "Class 11", "Class 12"],
                                  font=("Arial", 14),state="readonly",width=30)
    class_dropdown.set("Select your Class")
    class_dropdown.pack(padx=30, pady=(0, 15))

    # Section
    section_label = Label(content_frame,text="Section",font=("Arial", 14, "bold"),bg="white",fg=TEXT_COLOR,anchor="w")
    section_label.pack(fill="x", padx=30, pady=(5, 5))
    section_dropdown = ttk.Combobox(content_frame,values=["A", "B", "C"],font=("Arial", 14),state="readonly",width=30)
    section_dropdown.set("Select your Section")
    section_dropdown.pack(padx=30, pady=(0, 15))

    # Student Name
    name_label = Label(content_frame,text="Student name",font=("Arial", 14, "bold"),bg="white",fg=TEXT_COLOR,anchor="w")
    name_label.pack(fill="x", padx=30, pady=(5, 5))
    name_entry = Entry(content_frame,font=("Arial", 13),width=32,relief="solid",bd=1)
    name_entry.pack(padx=30, fill="x", ipady=4)

    # Placeholder
    placeholder = "Enter your name"
    name_entry.insert(0, placeholder)
    name_entry.config(fg="gray")

    def remove_placeholder(event):
        if name_entry.get() == placeholder:
            name_entry.delete(0, END)
            name_entry.config(fg=TEXT_COLOR)

    def add_placeholder(event):
        if name_entry.get() == "":
            name_entry.insert(0, placeholder)
            name_entry.config(fg="gray")
    name_entry.bind("<FocusIn>", remove_placeholder)
    name_entry.bind("<FocusOut>", add_placeholder)

    # Login function
    def login():
        selected_class = class_dropdown.get()
        selected_section = section_dropdown.get()
        student_name = name_entry.get().strip()
        if selected_class == "Select your Class" or selected_class == "":
            messagebox.showwarning("Missing Details","Please select your class")
            return

        if selected_section == "Select your Section" or selected_section == "":
            messagebox.showwarning("Missing Details","Please select your section")
            return

        if student_name == "" or student_name == placeholder:
            messagebox.showwarning("Missing Details","Please enter your name")
            return
        messagebox.showinfo("Student Details",
                            f"Class: {selected_class}\n"f"Section: {selected_section}\n"f"Name: {student_name}")
        window.unbind("<Configure>")
        show_book_selection(window,selected_class,selected_section,student_name)

    # Login Button
    login_button = Button(content_frame,text="LOGIN",font=("Arial", 12, "bold"),bg=ACCENT,fg="white",
                          activebackground="#8E1D27",activeforeground="white",relief="flat",cursor="hand2",command=login)
    login_button.pack(fill="x", padx=55, pady=(15, 0), ipady=8)

    # Back function
    def go_back():
        window.unbind("<Configure>")
        from role_selection import show_role_selection
        show_role_selection(window)

    # Back button
    back_button = Button(content_frame,text="← Back",font=("Arial", 12),bg="white",fg=ACCENT,
                         activebackground="white",activeforeground="#8E1D27",relief="flat",cursor="hand2",command=go_back)
    back_button.pack(pady=10)

    # Initial background resize
    window.after(100, resize_background)