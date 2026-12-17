
from tkinter import *
from tkinter import ttk, messagebox
from pathlib import Path
from PIL import Image, ImageTk, ImageOps

from database import get_books

# COLORS
BG = "#F8F1E5"
ACCENT = "#B32632"
TEXT_COLOR = "#222222"
GRAY = "#777777"
BACKGROUND_IMAGE = Path(__file__).with_name("guide_selection.png")

# CLEAR PREVIOUS PAGE
def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)

def add_background(window):
    original_image = Image.open(BACKGROUND_IMAGE).convert("RGB")
    bg_label = Label(window, bd=0)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
    bg_label.lower()

    def resize_background(event=None):
        width = window.winfo_width()
        height = window.winfo_height()
        if width < 2 or height < 2:
            return
        resized = ImageOps.fit(original_image,(width, height),method=Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        bg_label.config(image=photo)
        bg_label.image = photo
    window.bind("<Configure>", resize_background)
    window.after(100, resize_background)
# CLASS-WISE SUBJECTS
SUBJECTS_BY_CLASS = {
    "6": ["English", "Tamil", "Social", "Science", "Mathematics",
          "Artificial Intelligence", "Physical Education (PET)",
          "Hindi", "Computer Science"],
    "7": ["English", "Tamil", "Social", "Science", "Mathematics",
          "Artificial Intelligence", "Physical Education (PET)",
          "Hindi", "Computer Science"],
    "8": ["English", "Tamil", "Social", "Science", "Mathematics",
          "Artificial Intelligence", "Physical Education (PET)",
          "Hindi", "Computer Science"],
    "9": ["English", "Tamil", "Social", "Science", "Mathematics",
          "Artificial Intelligence", "Physical Education (PET)",
          "Hindi", "Computer Science"],
    "10": ["English", "Tamil", "Social", "Science", "Mathematics",
           "Artificial Intelligence", "Physical Education (PET)",
           "Hindi", "Computer Science"],
    "11": ["English", "Mathematics", "Computer Science", "Biology",
           "Physics", "Chemistry", "Accountancy", "Data Science",
           "Artificial Intelligence", "Economics", "Business Studies",
           "Tamil"],
    "12": ["English", "Mathematics", "Computer Science", "Biology",
           "Physics", "Chemistry", "Accountancy",
           "Economics", "Business Studies", "Tamil"]
}

# COPY EXISTING CART
def cart_copy(existing_cart=None):
    if existing_cart is None:
        return []
    return [item.copy() for item in existing_cart]

# CHECK WHETHER TWO CART BOOKS ARE THE SAME
def same_cart_book(item1, item2):
    return (item1.get("category", "Guide") == item2.get("category", "Guide") and item1["book_name"].strip().casefold()
        == item2["book_name"].strip().casefold() and item1.get("book code", "").strip().casefold()
        == item2.get("book code", "").strip().casefold() and item1["subject"].strip().casefold()
        == item2["subject"].strip().casefold() and item1.get("publisher", "").strip().casefold()
        == item2.get("publisher", "").strip().casefold())


# PAGE HEADING
def page_heading(parent, heading, description=""):
    Label(parent,text=heading,font=("Arial", 22, "bold"),fg=ACCENT,bg=BG).pack(pady=(20, 5))

    if description:
        Label(parent,text=description,font=("Arial", 11),fg=GRAY,bg=BG).pack(pady=(0, 15))

def show_guide_subjects(window, student_name, student_class,student_section, existing_cart=None):
    from subject_selection import show_subject
    show_subject(window,student_class,student_section,student_name,existing_cart)

# OPEN RESERVATION REVIEW PAGE
def open_review(window, cart, student_name,student_class, student_section):
    from reservation import show_reservation_review
    show_reservation_review(window,cart,student_name,student_class,student_section)

# DISPLAY GUIDES IN TABLE FORMAT
def show_guides_page(window, subject, student_name,student_class, student_section,existing_cart=None):
    clear_page(window)
    # ADD BACKGROUND IMAGE
    add_background(window)
    cart = cart_copy(existing_cart)

    # CENTERED CONTENT PANEL
    main_frame = Frame(window,bg=BG,highlightbackground="#C9A66B",highlightthickness=2)
    main_frame.pack(expand=True,fill="both",padx=35,pady=25)
    page_heading(main_frame,subject + " Guides",f"Class {student_class} - Select your required guide")

    # LOAD BOOKS FROM BOOKS.CSV
    try:
        all_books = get_books(student_class, subject)

    except Exception as error:
        messagebox.showerror("CSV Error","Unable to read the book details from books.csv.\n"
            "Please check the CSV file before retrying.\n\n"+ str(error))
        return

    if not all_books:
        Label(main_frame,text="No guides are available for this subject.",font=("Arial", 12),fg=GRAY,bg=BG).pack(pady=30)
        Button(main_frame,text="Back",command=lambda: show_guide_subjects(window,student_name,student_class,
                                                                          student_section,cart)).pack(pady=10)
        return

    # TABLE
    table_frame = Frame(main_frame, bg=BG)
    table_frame.pack(fill="both",expand=True,pady=10,padx=25)
    columns = ("serial","book code","book_name","publisher","quantity")
    tree = ttk.Treeview(table_frame,columns=columns,show="headings",height=8)

    tree.heading("serial", text="S.No")
    tree.heading("book code", text="Book Code")
    tree.heading("book_name", text="Guide Name")
    tree.heading("publisher", text="Publisher")
    tree.heading("quantity", text="Available")

    tree.column("serial", width=55, anchor="center")
    tree.column("book code", width=100, anchor="center")
    tree.column("book_name", width=220)
    tree.column("publisher", width=150)
    tree.column("quantity", width=90, anchor="center")

    scrollbar = ttk.Scrollbar(table_frame,orient="vertical",command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # STORE BOOK INFORMATION
    row_lookup = {}
    for index, book in enumerate(all_books, start=1):
        try:
            available = int(book.get("quantity", 0))
        except (ValueError, TypeError):
            available = 0

        row_id = tree.insert("","end",
            values=(index,book.get("book code", ""),book.get("book_name", ""),book.get("publisher", ""),available))
        row_lookup[row_id] = book

    # QUANTITY SELECTION
    selection_frame = Frame(main_frame, bg=BG)
    selection_frame.pack(pady=10)
    Label(selection_frame,text="Select Quantity:",font=("Arial", 11, "bold"),bg=BG).pack(side="left", padx=8)
    quantity_box = Spinbox(selection_frame,from_=1,to=20,width=5,font=("Arial", 11))
    quantity_box.pack(side="left")

    # CART LABEL
    cart_label = Label(main_frame,text=f"Books in Cart: {len(cart)}",font=("Arial", 11, "bold"),bg=BG,fg=ACCENT)
    cart_label.pack(pady=5)

    # ADD SELECTED BOOK TO CART
    def add_selected_book():
        selected_rows = tree.selection()
        if not selected_rows:
            messagebox.showwarning("Select Book","Please select a guide from the table.")
            return

        try:
            selected_quantity = int(quantity_box.get())
            if selected_quantity < 1:
                raise ValueError

        except ValueError:
            messagebox.showwarning("Invalid Quantity","Please enter a valid quantity.")
            return
        row_id = selected_rows[0]
        book = row_lookup[row_id]

        try:
            available = int(book.get("quantity", 0))
        except (ValueError, TypeError):
            available = 0

        new_item = {
            "book code": book.get("book code", ""),
            "book_name": book.get("book_name", ""),
            "author": "",
            "publisher": book.get("publisher", ""),
            "subject": subject,
            "category": "Guide",
            "quantity": selected_quantity
        }

        # CHECK WHETHER BOOK ALREADY EXISTS IN CART
        existing_item = None
        for item in cart:
            if same_cart_book(item, new_item):
                existing_item = item
                break
        already_selected = (existing_item["quantity"] if existing_item else 0)
        remaining = available - already_selected
        if selected_quantity > remaining:
            messagebox.showwarning("Insufficient Stock",f"Only {remaining} more copies are available ""for this guide.")
            return

        if existing_item:
            existing_item["quantity"] += selected_quantity

        else:
            cart.append(new_item)

        cart_label.config(text=f"Books in Cart: {len(cart)}")

        messagebox.showinfo("Added Successfully",f"{selected_quantity} copy/copies of "f"{book.get('book_name', '')} added to your cart.")

    Button(main_frame,text="Add Selected Book",command=add_selected_book,bg=ACCENT,fg="white",font=("Arial", 11, "bold"),
           relief="flat",width=22).pack(pady=8)

    # BOTTOM BUTTONS
    button_frame = Frame(main_frame, bg=BG)
    button_frame.pack(pady=12)
    Button(button_frame,text="Back to Subjects",
           command=lambda: show_guide_subjects(window,student_name,student_class,student_section,cart),
           bg="#EEEEEE",fg=TEXT_COLOR,width=18).pack(side="left", padx=10)
    Button(button_frame,text="Review Reservation",
           command=lambda: open_review(window,cart,student_name,student_class,student_section),
           bg=ACCENT,fg="white",font=("Arial", 10, "bold"),width=20).pack(side="left", padx=10)

# ALIAS FOR OLDER FUNCTION NAME
def show_guide_popup(window, student_name, student_class,student_section, existing_cart=None):
    show_guide_subjects(window,student_name,student_class,student_section,existing_cart)