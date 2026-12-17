
from tkinter import *
from tkinter import ttk, messagebox
import csv
from pathlib import Path
from PIL import Image, ImageTk

BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT = "#222222"

BOOKS_FILE = Path(__file__).with_name("books.csv")
BACKGROUND_FILE = Path(__file__).with_name("adding_books.png")

BOOK_FIELDS = ["book code", "class", "subject","book_name", "publisher", "quantity", "available"]

def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()

def show_add_books(window):
    clear_page(window)
    window.configure(bg=BG)
    # Background image
    try:
        original_image = Image.open(BACKGROUND_FILE)
        bg_label = Label(window)
        bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        def resize_background(event=None):
            width = window.winfo_width()
            height = window.winfo_height()
            if width <= 1 or height <= 1:
                return
            resized = original_image.resize((width, height),Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(resized)
            bg_label.configure(image=photo)
            bg_label.image = photo

        window.bind("<Configure>", resize_background)
        window.after(100, resize_background)

    except Exception as error:
        messagebox.showerror("Image Error",f"Unable to load background image:\n{error}")

    main_frame = Frame(window,bg="#FFFDF8",padx=35,pady=20,highlightbackground=ACCENT,highlightthickness=2)
    main_frame.place(relx=0.5,rely=0.5,anchor="center")

    # Heading
    Label(main_frame,text="ADD NEW BOOKS",font=("Arial", 22, "bold"),fg=ACCENT,bg="#FFFDF8").pack(pady=(5, 5))
    Label(main_frame,text="Enter the details of the book",font=("Arial", 11),fg="gray",bg="#FFFDF8").pack(pady=5)

    # Form frame
    form_frame = Frame(main_frame, bg="#FFFDF8")
    form_frame.pack(pady=10)
    entries = {}

    # Create form fields
    def create_field(label_text, row, key):
        (Label(form_frame,text=label_text,font=("Arial", 11, "bold"),bg="#FFFDF8",fg=TEXT).grid(row=row,column=0,
                                                                                                sticky="w",pady=8,padx=15))
        entry = Entry(form_frame,font=("Arial", 11),width=30,relief="solid",bd=1)
        entry.grid(row=row,column=1,pady=8,padx=15,ipady=5)
        entries[key] = entry
    create_field("Book Code", 0, "book code")
    create_field("Book Name", 1, "book_name")

    # Class dropdown
    Label(form_frame,text="Class",font=("Arial", 11, "bold"),bg="#FFFDF8",fg=TEXT).grid(row=2,column=0,
                                                                                        sticky="w",pady=8,padx=15)
    class_box = ttk.Combobox(form_frame,
                             values=["Class 6", "Class 7", "Class 8","Class 9", "Class 10", "Class 11", "Class 12"],
                             state="readonly",font=("Arial", 11),width=28)
    class_box.grid(row=2,column=1,pady=8,padx=15)
    entries["class"] = class_box
    create_field("Subject", 3, "subject")
    create_field("Publisher", 4, "publisher")
    create_field("Quantity", 5, "quantity")

    # Save book function
    def save_book():
        book_data = {}
        for key, widget in entries.items():
            book_data[key] = widget.get().strip()

        # Validation
        if any(value == "" for value in book_data.values()):
            messagebox.showwarning("Missing Details","Please fill in all the fields.")
            return
        try:
            quantity = int(book_data["quantity"])
            if quantity <= 0:
                raise ValueError

        except ValueError:

            messagebox.showerror("Invalid Quantity","Please enter a valid positive quantity.")
            return

        file_exists = BOOKS_FILE.exists()
        existing_books = []

        # Read existing books
        if file_exists:
            with open(BOOKS_FILE,"r",newline="",encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != BOOK_FIELDS:
                    messagebox.showerror("CSV Error","The books.csv headings do not match ""the expected headings.")
                    return
                for book in reader:
                    existing_books.append(book)

        # Check duplicate book code
        for book in existing_books:
            if book["book code"].strip().lower() == \
                    book_data["book code"].lower():
                messagebox.showwarning("Duplicate Book Code","This book code already exists.")
                return
        # Set quantities
        book_data["quantity"] = quantity
        book_data["available"] = quantity
        # Write into CSV
        try:
            with open(BOOKS_FILE,"a",newline="",encoding="utf-8") as file:
                writer = csv.DictWriter(file,fieldnames=BOOK_FIELDS)
                if not file_exists or BOOKS_FILE.stat().st_size == 0:
                    writer.writeheader()
                writer.writerow(book_data)

            messagebox.showinfo("Success","Book added successfully!")
            # Clear all fields
            for widget in entries.values():
                widget.delete(0, END)

        except OSError as error:
            messagebox.showerror("File Error",f"Unable to save book: {error}")

    # Buttons
    button_frame = Frame(main_frame,bg="#FFFDF8")
    button_frame.pack(pady=12)
    Button(button_frame,text="Add Book",font=("Arial", 11, "bold"),bg=ACCENT,fg="white",width=15,relief="flat",
           cursor="hand2",command=save_book).grid(row=0, column=0, padx=10)

    def go_back():
        window.unbind("<Configure>")
        from librarian_dashboard import show_librarian_dashboard
        show_librarian_dashboard(window)
    Button(button_frame,text="Back",font=("Arial", 11),bg="#EEEEEE",fg=TEXT,width=15,relief="flat",cursor="hand2",command=go_back
           ).grid(row=0, column=1, padx=10)