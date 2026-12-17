
from tkinter import *
from tkinter import ttk, messagebox
import csv
from pathlib import Path
try:
    from PIL import Image as PILImage
    from PIL import ImageTk as PILImageTk
except ImportError:
    PILImage = None
    PILImageTk = None
# COLOURS
BG = "#111936"
ACCENT = "#B32632"
TEXT_COLOR = "#FFFFFF"
GRAY = "#E5DDF5"
STORYBOOKS_FILE = Path(__file__).with_name("story_books.csv")
BACKGROUND_FILE = Path(__file__).with_name("story_book_selection.png")
# CLEAR PREVIOUS PAGE
def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()

# COPY EXISTING CART
def cart_copy(existing_cart=None):
    if existing_cart is None:
        return []
    return [item.copy() for item in existing_cart]

# CHECK WHETHER TWO CART ITEMS ARE THE SAME
def same_cart_book(item1, item2):
    return (item1.get("book code") == item2.get("book code")and item1.get("category") == item2.get("category"))

# READ STORYBOOK DETAILS FROM CSV
def get_storybooks():
    if not STORYBOOKS_FILE.exists():
        messagebox.showerror("File Not Found","Please check whether story_books.csv exists.")
        return []
    try:
        with open(STORYBOOKS_FILE,"r",newline="",encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                messagebox.showerror("CSV Error","CSV file has no column headings.")
                return []
            headers = {" ".join(header.strip().lower().split()): header
                for header in reader.fieldnames}
            required = ["book code","book name","author","main core","quantity"]
            missing = [heading for heading in required
                if heading not in headers]

            if missing:
                messagebox.showerror("CSV Heading Error","Missing columns: "+ ", ".join(missing)
                                     + "\n\nActual headings: "+ ", ".join(reader.fieldnames))
                return []
            storybooks = []

            for index, row in enumerate(reader):
                book = {}
                for heading in required:
                    actual_heading = headers[heading]
                    book[heading] = (row.get(actual_heading) or "").strip()

                # GENERATE CODE IF CSV BOOK CODE IS EMPTY
                if not book["book code"]:
                    book["book code"] = ("STORY-" + str(index + 1).zfill(3))
                storybooks.append(book)
            return storybooks
    except Exception as error:
        messagebox.showerror("Error", str(error))
        return []

# RETURN TO BOOK SELECTION PAGE
def show_book_selection_page(window,student_name,selected_class,selected_section,existing_cart=None):
    from book_selection import show_book_selection
    show_book_selection(window,student_name,selected_class,selected_section,existing_cart)

from tkinter import *
from tkinter import ttk, messagebox
import csv
from pathlib import Path

# COLOURS
BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT_COLOR = "#222222"
GRAY = "#777777"
STORYBOOKS_FILE = Path(__file__).with_name("story_books.csv")

# CLEAR PREVIOUS PAGE
def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)

# COPY EXISTING CART
def cart_copy(existing_cart=None):
    if existing_cart is None:
        return []
    return [item.copy() for item in existing_cart]

# CHECK WHETHER TWO CART ITEMS ARE THE SAME
def same_cart_book(item1, item2):
    return (item1.get("book code", "").strip().casefold()== item2.get("book code", "").strip().casefold()
            and item1.get("category", "").strip().casefold()== item2.get("category", "").strip().casefold())

# READ STORYBOOK DETAILS FROM CSV
def get_storybooks():
    if not STORYBOOKS_FILE.exists():
        messagebox.showerror("File Not Found","Please check whether story_books.csv exists.")
        return []

    try:
        with open(STORYBOOKS_FILE,"r",newline="",encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                messagebox.showerror("CSV Error","CSV file has no column headings.")
                return []
            headers = {" ".join(header.strip().lower().split()): header
                for header in reader.fieldnames}
            required = ["book code","book name","author","main core","quantity"]
            missing = [
                heading for heading in required
                if heading not in headers]
            if missing:
                messagebox.showerror("CSV Heading Error","Missing columns: "+ ", ".join(missing))
                return []
            storybooks = []

            for index, row in enumerate(reader):
                book = {}
                for heading in required:
                    actual_heading = headers[heading]
                    book[heading] = (row.get(actual_heading) or "").strip()

                if not book["book code"]:
                    book["book code"] = ("STORY-" + str(index + 1).zfill(3))
                storybooks.append(book)
            return storybooks

    except Exception as error:
        messagebox.showerror("Error",str(error))
        return []

# RETURN TO BOOK SELECTION PAGE
def show_book_selection_page(window,student_name,selected_class,selected_section,existing_cart=None):
    from book_selection import show_book_selection
    show_book_selection(window,student_name,selected_class,selected_section,existing_cart)

# OPEN RESERVATION REVIEW PAGE
def open_review(window,cart,student_name,selected_class,selected_section):
    if not cart:
        messagebox.showwarning("Empty Cart","Please select at least one book.")
        return
    from reservation import show_reservation_review
    show_reservation_review(window,cart,student_name,selected_class,selected_section)

def set_storybook_background(window):
    if not BACKGROUND_FILE.exists():
        messagebox.showerror("Background Image Not Found","Please keep story_book_selection.png "
                                                          "in the same folder as story_book.py.")
        window.configure(bg=BG)
        return
    window.update_idletasks()
    width = max(window.winfo_width(), 900)
    height = max(window.winfo_height(), 600)

    try:
        if PILImage is not None and PILImageTk is not None:
            image = PILImage.open(BACKGROUND_FILE).convert("RGB")
            image = image.resize((width, height),PILImage.Resampling.LANCZOS)
            photo = PILImageTk.PhotoImage(image)

        else:
            photo = PhotoImage(file=str(BACKGROUND_FILE))

        background_label = Label(window,image=photo,bd=0)
        background_label.image = photo
        background_label.place(x=0,y=0,relwidth=1,relheight=1)
        background_label.lower()
        window.storybook_background_label = background_label
        window.storybook_background_image = photo
    except Exception as error:
        messagebox.showerror("Background Image Error",str(error))
        window.configure(bg=BG)

# STORYBOOK SELECTION PAGE
def show_storybooks_page(window,student_name,selected_class,selected_section,existing_cart=None):
    clear_page(window)
    set_storybook_background(window)
    cart = cart_copy(existing_cart)

    # HEADING
    Label(window,text="Story Books",font=("Arial", 22, "bold"),bg=BG,fg=ACCENT).pack(pady=(30, 5))
    Label(window,text="Select your favourite storybooks",font=("Arial", 12),bg=BG,fg=GRAY).pack(pady=(0, 25))
    # READ CSV
    storybooks = get_storybooks()
    # TABLE FRAME
    table_frame = Frame(window, bg=BG)
    table_frame.pack(padx=23,pady=0,fill="both",expand=True)
    columns = ("S.No","Storybook Name","Author","Main Core","Available")
    style = ttk.Style()
    style.configure("Treeview",font=("Arial", 10),rowheight=28)
    style.configure("Treeview.Heading",font=("Arial", 10))

    tree = ttk.Treeview(table_frame,columns=columns,show="headings",height=14,selectmode="browse")
    tree.heading("S.No", text="S.No")
    tree.heading("Storybook Name", text="Storybook Name")
    tree.heading("Author", text="Author")
    tree.heading("Main Core", text="Main Core")
    tree.heading("Available", text="Available")

    tree.column("S.No", width=90, anchor=CENTER)
    tree.column("Storybook Name", width=300, anchor=W)
    tree.column("Author", width=220, anchor=W)
    tree.column("Main Core", width=470, anchor=W)
    tree.column("Available", width=130, anchor=CENTER)
    scrollbar = ttk.Scrollbar(table_frame,orient=VERTICAL,command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side=RIGHT,fill=Y)
    tree.pack(side=LEFT,fill="both",expand=True)

    # INSERT BOOK DETAILS
    book_details = {}
    for index, book in enumerate(storybooks):
        tree.insert("",END,iid=str(index),
            values=(index + 1,
                book.get("book name", ""),
                book.get("author", ""),
                book.get("main core", ""),
                book.get("quantity", "")))
        book_details[str(index)] = book

    # EMPTY BOOK CHECK
    if not storybooks:
        Label(window,text="No storybooks available.",font=("Arial", 12),bg=BG,fg=GRAY).pack(pady=10)

    # QUANTITY SELECTION
    quantity_frame = Frame(window, bg=BG)
    quantity_frame.pack(pady=(15, 5))
    Label(quantity_frame,text="Select Quantity:",font=("Arial", 11, "bold"),bg=BG,
          fg=TEXT_COLOR).grid(row=0, column=0, padx=5)
    quantity_var = StringVar(value="1")

    Spinbox(quantity_frame,from_=1,to=10,textvariable=quantity_var,width=7,
            font=("Arial", 11)).grid(row=0, column=1, padx=5)

    # CART COUNT
    cart_count_label = Label(window,text="Books in Cart: 0",font=("Arial", 11, "bold"),bg=BG,fg=ACCENT)
    cart_count_label.pack(pady=10)

    def update_cart_count():
        total = sum(int(item.get("quantity", 0))
            for item in cart)

        cart_count_label.config(text=f"Books in Cart: {total}")
    update_cart_count()

    # ADD BOOK TO CART
    def add_to_cart():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Book","Please select a storybook first.")
            return
        selected_id = selected[0]
        book = book_details[selected_id]
        # VALIDATE QUANTITY
        try:
            selected_quantity = int(quantity_var.get())
            if selected_quantity <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity","Please enter a valid quantity.")
            return

        # GET AVAILABLE QUANTITY
        try:
            available_quantity = int(book.get("quantity", ""))
            if available_quantity < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid CSV Data","Please check the Quantity column.")
            return

        if available_quantity == 0:
            messagebox.showwarning("Out of Stock","This storybook is currently unavailable.")
            return

        # CREATE CART ITEM
        new_item = {"book code": book.get("book code", ""),"book_name": book.get("book name", ""),
                    "author": book.get("author", ""),"publisher": "","subject": "Story Books",
                    "category": "Story Book","quantity": selected_quantity}

        # CHECK EXISTING BOOK
        existing_item = None
        for item in cart:
            if same_cart_book(item, new_item):
                existing_item = item
                break
        current_quantity = (int(existing_item.get("quantity", 0))
            if existing_item else 0)

        # CHECK AVAILABILITY
        if current_quantity + selected_quantity > available_quantity:
            remaining = available_quantity - current_quantity
            messagebox.showwarning("Insufficient Quantity",f"Only {remaining} more copies are available.")
            return

        # ADD OR UPDATE CART
        if existing_item:
            existing_item["quantity"] += selected_quantity
        else:
            cart.append(new_item)
        update_cart_count()
        messagebox.showinfo("Added Successfully",f"{book.get('book name', '')} added to your cart.")

    # ADD SELECTED BOOK BUTTON
    Button(window,text="Add Selected Book",font=("Arial", 11, "bold"),bg=ACCENT,fg="white",width=23,command=add_to_cart
           ).pack(pady=(0, 15))

    # BOTTOM BUTTONS
    button_frame = Frame(window, bg=BG)
    button_frame.pack(pady=(0, 18))

    # BACK BUTTON
    Button(button_frame,text="Back to Book Selection",font=("Arial", 10),bg="#E5E5E5",fg=TEXT_COLOR,width=22,
           command=lambda: show_book_selection_page(window,student_name,selected_class,selected_section,cart)
           ).grid(row=0, column=0, padx=10)

    # REVIEW RESERVATION BUTTON
    Button(button_frame,text="Review Reservation",font=("Arial", 10, "bold"),bg=ACCENT,fg="white",width=22,
        command=lambda: open_review(window,cart,student_name,selected_class,selected_section)).grid(row=0, column=1, padx=10)

# ALIAS FUNCTION
def show_storybooks(window,student_name,selected_class,selected_section,existing_cart=None):
    show_storybooks_page(window,student_name,selected_class,selected_section,existing_cart)