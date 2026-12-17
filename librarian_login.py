
from tkinter import *
from tkinter import messagebox
from pathlib import Path
from PIL import Image, ImageTk

# Colors
BG = "#FFFFFF"
ACCENT = "#B32632"
GRAY = "#777777"
TEXT_COLOR = "#222222"
LOGIN_IMAGE = Path(__file__).with_name("librarian_login.png")

def show_librarian_login(window):
    # Clear previous page
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)
    #FULL WINDOW BACKGROUND
    background_label = Label(window, bd=0)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)
    def resize_background(event):
        if event.widget != window:
            return
        width = event.width
        height = event.height
        if width <= 1 or height <= 1:
            return
        original_image = Image.open(LOGIN_IMAGE)
        resized_image = original_image.resize((width, height),Image.Resampling.LANCZOS)
        bg_photo = ImageTk.PhotoImage(resized_image)
        background_label.config(image=bg_photo)
        background_label.image = bg_photo
    window.bind("<Configure>", resize_background)

    # Initial background
    window.update_idletasks()
    resize_background(type("Event", (), {"widget": window,"width": window.winfo_width(),"height": window.winfo_height()})()
    )
    #LOGIN FORM
    content_frame = Frame(window,bg="white",padx=5,pady=10)
    content_frame.place(relx=0.5,rely=0.5,anchor="center")
    # Description
    Label(content_frame,text="Login to access the librarian dashboard",font=("Arial", 13),
          bg="white",fg=GRAY).pack(pady=(5, 20))
    # Librarian ID
    Label(content_frame,text="Librarian ID",font=("Arial", 14),bg="white",
          fg=TEXT_COLOR,anchor="w").pack(fill="x", pady=5)
    id_entry = Entry(content_frame,font=("Arial", 14),width=30,relief="solid",bd=1)
    id_entry.pack(pady=(0, 15), ipady=7)
    # Password
    Label(content_frame,text="Password",font=("Arial", 14),bg="white",fg=TEXT_COLOR,anchor="w").pack(fill="x", pady=5)
    password_entry = Entry(content_frame,font=("Arial", 14),width=30,relief="solid",bd=1,show="*")
    password_entry.pack(pady=(0, 5), ipady=7)

    # Show password
    show_password_var = BooleanVar(value=False)
    def toggle_password():
        if show_password_var.get():
            password_entry.config(show="")
        else:
            password_entry.config(show="*")

    Checkbutton(content_frame,text="Show Password",font=("Arial", 10),bg="white",fg=GRAY,
                variable=show_password_var,command=toggle_password).pack(anchor="w", pady=(0, 10))

    # Login function
    def login():
        librarian_id = id_entry.get().strip()
        password = password_entry.get().strip()
        if librarian_id == "" or password == "":
            messagebox.showwarning("Missing Details","Please enter Librarian ID and Password.")
            return
        messagebox.showinfo("Login","Login details entered successfully.")
        from librarian_dashboard import show_librarian_dashboard
        window.unbind("<Configure>")
        show_librarian_dashboard(window)
    # Login button
    Button(content_frame,text="Login",font=("Arial", 14, "bold"),bg=ACCENT,fg="white",width=28,height=2,command=login,
           activebackground="#8F1D27",activeforeground="white",relief="flat",cursor="hand2").pack(pady=8)

    # Back button
    def go_back():
        window.unbind("<Configure>")
        from role_selection import show_role_selection
        show_role_selection(window)
    Button(content_frame,text="← Back",font=("Arial", 12),bg="white",fg=ACCENT,relief="flat",cursor="hand2",
           command=go_back).pack(pady=5)