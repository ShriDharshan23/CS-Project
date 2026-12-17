from tkinter import *
from tkinter import ttk, messagebox
import secrets
from pathlib import Path
from PIL import Image, ImageTk
from database import confirm_reservation
BG = "#FFFFFF"
ACCENT = "#B32632"
TEXT_COLOR = "#222222"
GRAY = "#777777"
PARCHMENT = "#E9B45B"
CART_BG_IMAGE = Path(__file__).with_name("reservation_review.png")
SUCCESS_BG_IMAGE = Path(__file__).with_name("reservation_review.png")
TOKEN_BG_IMAGE = Path(__file__).with_name("token_background.png")

def set_page_background(window, image_path):
    try:
        original = Image.open(image_path).convert("RGB")
    except Exception as error:
        messagebox.showerror("Background Image Error",
                             f"Could not load background image:\n{image_path}\n\n{error}")
        return
    background = Label(window, bd=0, highlightthickness=0)
    background.place(x=0, y=0, relwidth=1, relheight=1)
    background.lower()

    def resize_background(event=None):
        width = max(window.winfo_width(), 1)
        height = max(window.winfo_height(), 1)
        resized = original.resize((width, height), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(resized)
        background.configure(image=photo)
        background.image = photo
    window._page_bg_bind_id = window.bind("<Configure>", resize_background, add="+")
    window.after_idle(resize_background)

def clear_page(window):
    old_bind_id = getattr(window, "_page_bg_bind_id", None)
    if old_bind_id:
        try:
            window.unbind("<Configure>", old_bind_id)
        except Exception:
            pass
        window._page_bg_bind_id = None

    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)

def page_heading(parent, heading, description="", background=BG):
    Label(parent,text=heading,font=("Arial", 22, "bold"),fg=ACCENT,bg=background).pack(pady=(20, 5))
    if description:
        Label(parent,text=description,font=("Arial", 11),fg=GRAY,bg=background).pack(pady=(0, 15))

def generate_token():
    return "BB-" + secrets.token_hex(3).upper()

def show_reservation_review(window, cart, student_name, student_class, student_section):
    clear_page(window)
    set_page_background(window, CART_BG_IMAGE)
    main_frame = Frame(window, bg=PARCHMENT)
    main_frame.pack(expand=True, fill="both", padx=24, pady=18)
    page_heading(main_frame,"Reservation Review","Check your selected storybooks and guidebooks",
                 background=PARCHMENT)

    Label(main_frame,
          text=(
            f"Student: {student_name}     "
            f"Class: {student_class}     "
            f"Section: {student_section}"),font=("Arial", 11, "bold"),bg=PARCHMENT,fg=TEXT_COLOR).pack(pady=10)
    table_frame = Frame(main_frame, bg=BG)
    table_frame.pack(fill="both", expand=True, pady=10)
    columns = ("serial", "book_type", "book_name","subject", "publisher", "quantity")
    tree_style = ttk.Style(window)
    tree_style.configure("Cart.Treeview",background="#F4D49A",fieldbackground="#F4D49A",foreground=TEXT_COLOR,rowheight=27)
    tree_style.configure("Cart.Treeview.Heading",background="#E8B66B",foreground=TEXT_COLOR,font=("Arial", 10, "bold"))

    tree = ttk.Treeview(table_frame,columns=columns,show="headings",height=9,style="Cart.Treeview")

    tree.heading("serial", text="S.No")
    tree.heading("book_type", text="Book Type")
    tree.heading("book_name", text="Book Name")
    tree.heading("subject", text="Subject")
    tree.heading("publisher", text="Publisher")
    tree.heading("quantity", text="Quantity")

    tree.column("serial", width=50, anchor="center")
    tree.column("book_type", width=100, anchor="center")
    tree.column("book_name", width=220)
    tree.column("subject", width=120)
    tree.column("publisher", width=120)
    tree.column("quantity", width=80, anchor="center")

    scrollbar = ttk.Scrollbar(table_frame,orient="vertical",command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    total_label = Label(main_frame,text="Total Copies Selected: 0",font=("Arial", 12, "bold"),fg=ACCENT,bg=PARCHMENT)
    total_label.pack(pady=8)

    def refresh_table():
        for row in tree.get_children():
            tree.delete(row)
        total = 0
        for index, item in enumerate(cart, start=1):
            book_type = item.get("category", "Guide")
            if book_type == "Story Book":
                display_type = "Storybook"
            else:
                display_type = "Guide"
            quantity = int(item.get("quantity", 0))
            total += quantity
            tree.insert("","end",id=str(index),values=(index,display_type,item.get("book_name", ""),
                    item.get("subject", ""),item.get("publisher", ""),quantity))
        total_label.config(text=f"Total Copies Selected: {total}")
    refresh_table()

    # REMOVE SELECTED BOOK
    def remove_book():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Book","Please select a book to remove.")
            return
        index = int(selected[0]) - 1
        book_name = cart[index]["book_name"]
        if messagebox.askyesno("Remove Book",f"Do you want to remove {book_name}?"):
            cart.pop(index)
            refresh_table()

    # CHANGE QUANTITY
    def change_quantity():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Select Book","Please select a book first.")
            return
        index = int(selected[0]) - 1
        item = cart[index]
        popup = Toplevel(window)
        popup.title("Change Quantity")
        popup.geometry("300x180")
        popup.configure(bg=BG)
        popup.transient(window)
        popup.grab_set()
        Label(popup,text="Enter New Quantity",font=("Arial", 12, "bold"),bg=BG).pack(pady=15)
        quantity_box = Spinbox(popup,from_=1,to=20,width=8,font=("Arial", 11))
        quantity_box.delete(0, "end")
        quantity_box.insert(0, str(item["quantity"]))
        quantity_box.pack(pady=5)

        def save_quantity():
            try:
                quantity = int(quantity_box.get())
                if quantity < 1:
                    raise ValueError
            except ValueError:
                messagebox.showwarning("Invalid Quantity","Enter a valid quantity.")
                return
            item["quantity"] = quantity
            refresh_table()
            popup.destroy()

        Button(popup,text="Save",command=save_quantity,bg=ACCENT,fg="white",width=12).pack(pady=15)

    # BUTTONS
    cart_buttons = Frame(main_frame, bg=BG)
    cart_buttons.pack(pady=10)
    Button(cart_buttons,text="Remove Book",command=remove_book,bg="#EEEEEE",fg=TEXT_COLOR,width=15
           ).pack(side="left", padx=5)
    Button(cart_buttons,text="Change Quantity",command=change_quantity,bg="#EEEEEE",fg=TEXT_COLOR,width=17
           ).pack(side="left", padx=5)

    # CONFIRM RESERVATION
    def confirm():
        if not cart:
            messagebox.showwarning("Empty Cart","Please add at least one book.")
            return
        if not messagebox.askyesno("Confirm Reservation","Are you sure you want to confirm your reservation?"):
            return
        token = generate_token()

        try:
            success, message = confirm_reservation(token,student_name,student_class,student_section,cart)

            if not success:
                messagebox.showerror("Reservation Failed",message)
                return

            # Show success page first
            show_success_page(window,token,student_name,student_class,student_section)
        except Exception as error:
            messagebox.showerror("Reservation Error",str(error))

    Button(main_frame,text="Confirm Reservation",command=confirm,bg=ACCENT,fg="white",
           font=("Arial", 12, "bold"),width=25,relief="flat").pack(pady=12)

    # BACK TO BOOK SELECTION
    def go_back():
        from book_selection import show_book_selection
        show_book_selection(window,student_name,student_class,student_section,cart)

    Button(main_frame,text="Back to Book Selection",command=go_back,bg="#EEEEEE",fg=TEXT_COLOR,width=22).pack(pady=5)

# SUCCESS PAGE
def show_success_page(window, token, student_name, student_class, student_section):
    clear_page(window)
    set_page_background(window, SUCCESS_BG_IMAGE)
    main_frame = Frame(window, bg=PARCHMENT)
    main_frame.pack(expand=True)
    Label(main_frame,text="✓",font=("Arial", 55, "bold"),fg="green",bg=PARCHMENT).pack(pady=(65, 10))
    Label(main_frame,text="Registered Successfully!",font=("Arial", 23, "bold"),fg=ACCENT,bg=PARCHMENT).pack(pady=10)
    Label(main_frame,text="Your selected books have been registered.",font=("Arial", 12),fg=TEXT_COLOR,
          bg=PARCHMENT).pack(pady=8)
    Label(main_frame,text="Generating your reservation token...",font=("Arial", 12),fg=GRAY,bg=PARCHMENT).pack(pady=20)

    # Generate and display token after 2 seconds
    window.after(2000,lambda: show_token_page(window,token,student_name,student_class,student_section))

# TOKEN DISPLAY PAGE
def show_token_page(window, token, student_name, student_class, student_section):
    clear_page(window)
    try:
        original_background = Image.open(TOKEN_BG_IMAGE).convert("RGB")
    except Exception as error:
        messagebox.showerror("Background Image Error",
                             f"Could not load token background image:\\n{TOKEN_BG_IMAGE}\\n\\n{error}")
        return

    canvas = Canvas(window,bd=0,highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    copy_button = Button(window,text="Copy Token",
                         command=lambda: (window.clipboard_clear(),window.clipboard_append(token),messagebox.showinfo("Copied",
                                                                                       "Token copied successfully.")),bg="#EEEEEE",
    fg=TEXT_COLOR,width=18)

    def draw_token_page(event=None):
        width = max(canvas.winfo_width(), 1)
        height = max(canvas.winfo_height(), 1)
        resampling = getattr(Image, "Resampling", Image)
        resized_background = original_background.resize((width, height),resampling.LANCZOS)
        background_photo = ImageTk.PhotoImage(resized_background)
        canvas.background_photo = background_photo
        canvas.delete("all")
        canvas.create_image(0, 0,image=background_photo,anchor="nw")
        center_x = width * 0.50
        canvas.create_text(center_x, height * 0.315,text="✓",font=("Arial", max(32, int(height * 0.070)), "bold"),
                           fill="#087A18")
        canvas.create_text(center_x, height * 0.405,text="Reservation Token",
                           font=("Arial", max(17, int(height * 0.034)), "bold"),fill=ACCENT)
        canvas.create_text(center_x, height * 0.495,text="Your Reservation Token",
                           font=("Arial", max(11, int(height * 0.021)), "bold"),fill="#382719")
        canvas.create_text(center_x, height * 0.575,text=token,
                           font=("Arial", max(22, int(height * 0.047)), "bold"),fill=ACCENT)
        canvas.create_window(center_x, height * 0.665,window=copy_button)
        canvas.create_text(center_x, height * 0.735,text=(
                "Please show this token to the librarian "
                "to collect your reserved books."),font=("Arial", max(9, int(height * 0.016)), "normal"),fill="#493522",
                           width=width * 0.43,justify="center")
    canvas.bind("<Configure>", draw_token_page)
    canvas.after(100, draw_token_page)
    def open_thank_you():
        from thank_you import show_thank_you
        show_thank_you(window)
    window.after(2000, open_thank_you)