from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
from students_login import show_student_login
from librarian_login import show_librarian_login
import os

BG = "#FFFFFF"
ACCENT = "#B32632"
NORMAL_BORDER = "#E5E5E5"
TEXT_COLOR = "white"
selected_role = None

def show_role_selection(window):
    global selected_role
    selected_role = None
    # Clear previous page
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg="white")
    window.state("zoomed")
    window.resizable(True, True)
    # Main Canvas
    canvas = Canvas(window,highlightthickness=0,bd=0)
    canvas.pack(fill="both", expand=True)

    # BACKGROUND IMAGE
    image_path = os.path.join(os.path.dirname(__file__),"role_selection.png")
    try:
        original_image = Image.open(image_path)
    except Exception as e:
        messagebox.showerror("Background Image Error",f"Unable to load role_selection\n{e}")
        return

    # Background image item
    background_photo = ImageTk.PhotoImage(original_image)
    background = canvas.create_image(0, 0,image=background_photo,anchor="nw")

    # Keep image reference
    canvas.background_photo = background_photo

    # SCHOOL NAME
    school_label = canvas.create_text(640, 50,text="Qnickway",font=("Arial", 22, "bold"),fill=TEXT_COLOR)

    # HEADING
    heading = canvas.create_text(640, 110,text="Choose Your Role",font=("Arial", 27, "bold"),fill=TEXT_COLOR)

    # # DECORATIVE LINES
    # left_line = canvas.create_line(370, 110, 500, 110,fill=ACCENT,width=2)
    # right_line = canvas.create_line(780, 110, 910, 110,fill=ACCENT,width=2)

    # STUDENT CARD
    student_card = canvas.create_rectangle(310, 155, 970, 305,fill="",outline=NORMAL_BORDER,width=2)
    student_text = canvas.create_text(640, 230,text="I'm a Student",font=("Arial", 22, "bold"),fill=TEXT_COLOR)

    # LIBRARIAN CARD
    librarian_card = canvas.create_rectangle(310, 330, 970, 480,fill="",outline=NORMAL_BORDER,width=2)
    librarian_text = canvas.create_text(640, 405,text="I'm a Librarian",font=("Arial", 22, "bold"),fill=TEXT_COLOR)

    # SELECTION
    def select_student(event=None):
        global selected_role
        selected_role = "Student"
        canvas.itemconfigure(student_card,outline=ACCENT,width=4)
        canvas.itemconfigure(librarian_card,outline=NORMAL_BORDER,width=2)

    def select_librarian(event=None):
        global selected_role
        selected_role = "Librarian"
        canvas.itemconfigure(librarian_card,outline=ACCENT,width=4)
        canvas.itemconfigure(student_card, outline=NORMAL_BORDER,width=2)

    # Make Student card clickable
    canvas.tag_bind(student_card,"<Button-1>",select_student)
    canvas.tag_bind(student_text,"<Button-1>",select_student)

    # Make Librarian card clickable
    canvas.tag_bind(librarian_card,"<Button-1>",select_librarian)
    canvas.tag_bind(librarian_text,"<Button-1>",select_librarian)

    # CONTINUE BUTTON
    def continue_button():
        if selected_role is None:
            messagebox.showwarning("Selection Required","Please select Student or Librarian.")
        elif selected_role == "Student":
            show_student_login(window)
        elif selected_role == "Librarian":
            show_librarian_login(window)
    continue_btn = Button(window,text="CONTINUE",font=("Arial", 14, "bold"),bg=ACCENT,fg="white",
                          activebackground="#8F1D27",activeforeground="white",relief="flat",cursor="hand2",
                          command=continue_button)
    button_window = canvas.create_window(640, 522,window=continue_btn,width=200,height=45)

    # AUTOMATIC BACKGROUND AND WIDGET RESIZING
    def resize_layout(event):
        width = event.width
        height = event.height
        if width < 2 or height < 2:
            return

        # Resize background image to window size
        resized_image = original_image.resize((width, height),Image.Resampling.LANCZOS)
        new_photo = ImageTk.PhotoImage(resized_image)
        canvas.itemconfigure(background,image=new_photo)
        canvas.background_photo = new_photo

        # Calculate positions
        center_x = width / 2

        # School name
        canvas.coords(school_label,center_x,height * 0.069)

        # Heading
        canvas.coords(heading,center_x,height * 0.153)

        # # Decorative lines
        # canvas.coords(left_line,center_x - 270,height * 0.153,center_x - 140,height * 0.153)
        # canvas.coords(right_line,center_x + 140,height * 0.153,center_x + 270,height * 0.153)

        # Card dimensions
        card_width = min(660, width * 0.85)
        card_height = height * 0.208
        left = center_x - card_width / 2
        right = center_x + card_width / 2

        # Student card
        student_top = height * 0.215
        student_bottom = student_top + card_height
        canvas.coords(student_card,left, student_top,right, student_bottom)
        canvas.coords(student_text,center_x,(student_top + student_bottom) / 2)

        # Librarian card
        librarian_top = height * 0.458
        librarian_bottom = librarian_top + card_height
        canvas.coords(librarian_card,left, librarian_top,right, librarian_bottom)
        canvas.coords(librarian_text,center_x,(librarian_top + librarian_bottom) / 2)

        # Continue button
        canvas.coords(button_window,center_x,height * 0.725)

    # Bind resize event
    canvas.bind("<Configure>", resize_layout)

    # Initial layout
    window.update_idletasks()