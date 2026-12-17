from tkinter import *
from tkinter import ttk, messagebox
import csv
from pathlib import Path
from datetime import datetime, timedelta
from PIL import Image, ImageTk

BG = "#08142E"       # Deep navy to match the magical library background
ACCENT = "#B32632"
TEXT = "#FFFFFF"
RESERVATIONS_FILE = Path(__file__).with_name("reservations.csv")
# All 12 columns used by database.py
RESERVATION_FIELDS = ["token","date_time","student_name","class","section","book_type","book code","book_name",
                      "publisher","subject","quantity","status"]

def clear_page(window):
    for widget in window.winfo_children():
        widget.destroy()
    window.configure(bg=BG)

#READ RESERVATIONS
def read_reservations():
    if not RESERVATIONS_FILE.exists():
        raise FileNotFoundError("reservations.csv was not found.")
    with open(RESERVATIONS_FILE,"r",newline="",encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames or []
        # Check that all required columns exist.
        missing_fields = [field for field in RESERVATION_FIELDS
            if field not in headers]
        if missing_fields:
            raise ValueError("Missing columns in reservations.csv: "+ ", ".join(missing_fields))
        reservations = list(reader)
    return reservations, headers


#DATE CHECK
def parse_date(date_text):
    date_text = date_text.strip()
    formats = ["%Y-%m-%d %H:%M:%S","%d-%m-%Y %H:%M:%S","%Y-%m-%d %H:%M"]

    try:
        return datetime.fromisoformat(date_text)
    except ValueError:
        pass

    for date_format in formats:
        try:
            return datetime.strptime(date_text, date_format)
        except ValueError:
            continue

    raise ValueError("Invalid reservation date format.")

#TOKEN VERIFICATION PAGE
def show_token_verification(window):
    clear_page(window)
    main_frame = Frame(window, bg=BG)
    main_frame.pack(fill="both", expand=True)

    #BACKGROUND IMAGE
    background_path = Path(__file__).with_name("token_verification.png")
    background_label = Label(main_frame, bg=BG, bd=0, highlightthickness=0)
    background_label.place(x=0, y=0, relwidth=1, relheight=1)
    background_label.lower()
    try:
        original_background = Image.open(background_path).convert("RGB")

        def resize_background(event=None):
            width = max(main_frame.winfo_width(), 1)
            height = max(main_frame.winfo_height(), 1)
            resized_image = original_background.resize((width, height),getattr(Image, "Resampling", Image).LANCZOS)
            background_photo = ImageTk.PhotoImage(resized_image)
            background_label.configure(image=background_photo)
            background_label.image = background_photo

        main_frame.bind("<Configure>", resize_background)
        main_frame.after(150, resize_background)

    except (OSError, AttributeError) as error:
        background_label.configure(bg=BG)
        print(f"Background image could not be loaded: {error}")
    Label(main_frame,text="Qnickway",font=("Arial", 23, "bold"),fg="#FFD36A",bg=BG).pack(pady=(25, 5))
    Label(main_frame,text="Token Verification",font=("Arial", 20, "bold"),fg=TEXT,bg=BG).pack(pady=5)
    Label(main_frame,text="Enter the student's reservation token",font=("Arial", 11),fg="#E8EAF2",
          bg=BG).pack(pady=5)

    # TOKEN ENTRY
    token_frame = Frame(main_frame, bg=BG)
    token_frame.pack(pady=15)
    Label(token_frame,text="Token Number:",font=("Arial", 11, "bold"),fg="white",bg=BG).pack(side=LEFT, padx=10)
    token_entry = Entry(token_frame,font=("Arial", 13),width=25,relief="solid",bd=1)
    token_entry.pack(side=LEFT, ipady=5)

    # RESERVATION DETAILS
    details_frame = Frame(main_frame,bg="#FCEBEC",highlightbackground=ACCENT,highlightthickness=1)
    details_frame.pack(pady=15,padx=40,fill="both",expand=True)
    details_label = Label(details_frame,text="Reservation details will appear here.",font=("Arial", 11),
                          bg="#FCEBEC",fg="#222222",justify=LEFT,anchor="nw")
    details_label.pack(padx=20,pady=20,anchor="nw")
    verified_token = None

    #VERIFY TOKEN
    def verify_token():
        nonlocal verified_token
        verified_token = None
        details_label.config(text="Reservation details will appear here.")
        issue_button.config(state=DISABLED)
        entered_token = token_entry.get().strip().upper()
        if not entered_token:
            messagebox.showwarning("Missing Token","Please enter a token number.")
            return

        try:
            reservations, headers = read_reservations()

        except (OSError, ValueError) as error:
            messagebox.showerror("File Error",str(error))
            return

        matching_rows = [row for row in reservations
            if row.get("token", "").strip().upper()
            == entered_token]

        if not matching_rows:
            messagebox.showerror("Invalid Token","This token does not exist.")
            return

        # Check reservation status.
        if any(
            row.get("status", "").strip().lower() != "reserved"
            for row in matching_rows):
            messagebox.showwarning("Token Already Used","This reservation is not available for issuing.")
            return
        # Check 24-hour expiry.
        try:
            for row in matching_rows:
                reserved_time = parse_date(row.get("date_time", ""))

                if datetime.now() - reserved_time > timedelta(hours=24):
                    messagebox.showerror("Token Expired","This reservation token has expired.")
                    return
        except ValueError as error:
            messagebox.showerror("Date Error",str(error))
            return

        # DISPLAY STUDENT DETAILS.
        first = matching_rows[0]
        book_details = ""
        for index, row in enumerate(matching_rows, start=1):
            book_type = row.get("book_type", "Guide")
            if book_type.strip().lower() in ("story book", "storybook", "story books"):
                display_type = "Storybook"
            else:
                display_type = "Guide"
            book_details += (
                f"\n{index}. {display_type}\n"
                f"Book Name: {row.get('book_name', '')}\n"
                f"Book Code: {row.get('book code', '')}\n"
                f"Subject: {row.get('subject', '')}\n"
                f"Publisher: {row.get('publisher', '')}\n"
                f"Quantity: {row.get('quantity', '')}\n")

        details_text = (
            "TOKEN VERIFIED SUCCESSFULLY!\n\n"
            f"Token Number: {entered_token}\n"
            f"Student Name: {first.get('student_name', '')}\n"
            f"Class: {first.get('class', '')}\n"
            f"Section: {first.get('section', '')}\n"
            "\nRESERVED BOOK DETAILS:\n"
            f"{book_details}\n"
            "Status: Reserved")

        details_label.config(text=details_text)
        verified_token = entered_token
        issue_button.config(state=NORMAL)
        messagebox.showinfo("Verification Successful","Token verified successfully!")

    # MARK AS ISSUE
    def mark_as_issued():
        nonlocal verified_token
        if not verified_token:
            return
        if not messagebox.askyesno("Confirm Issue",
            "Have all the books under this token been issued to the student?"):
            return
        try:
            reservations, headers = read_reservations()
            matching_rows = [row for row in reservations
                if row.get("token", "").strip().upper()
                == verified_token]
            if not matching_rows:
                raise ValueError("Reservation no longer exists.")

            if any(row.get("status", "").strip().lower() != "reserved"
                for row in matching_rows):
                messagebox.showwarning("Already Issued","This token has already been processed.")
                issue_button.config(state=DISABLED)
                verified_token = None
                return

            # Update every book belonging to this token.
            for row in matching_rows:
                row["status"] = "Issued"
            # Preserve all original CSV columns.
            temp_file = RESERVATIONS_FILE.with_name("reservations_temp.csv")
            with open(temp_file,"w",newline="",encoding="utf-8-sig") as file:
                writer = csv.DictWriter(file,fieldnames=headers)
                writer.writeheader()
                writer.writerows(reservations)

            # Replace original file.
            import os
            os.replace(temp_file, RESERVATIONS_FILE)
            messagebox.showinfo("Success","Book Issued Successfully!")

            from thank_you import show_thank_you
            show_thank_you(window)
            details_label.config(text=(
                    "BOOKS ISSUED SUCCESSFULLY!\n\n"
                    f"Token Number: {verified_token}\n"
                    f"Student Name: {matching_rows[0]['student_name']}\n"
                    f"Total Book Entries: {len(matching_rows)}\n"
                    "Reservation Status: Issued"))
            verified_token = None
            issue_button.config(state=DISABLED)
            token_entry.delete(0, END)

        except (OSError, ValueError) as error:
            messagebox.showerror("Error",f"Unable to update reservation: {error}")

    #BUTTONS
    button_frame = Frame(main_frame, bg=BG)
    button_frame.pack(pady=15)
    Button(button_frame,text="Verify Token",font=("Arial", 11, "bold"),bg=ACCENT,fg="white",width=16,relief="flat",
           cursor="hand2",command=verify_token).grid(row=0, column=0, padx=10)

    issue_button = Button(button_frame,text="Book Has Been Issued",font=("Arial", 11, "bold"),bg="#218838",fg="white",
                          width=22,relief="flat",cursor="hand2",state=DISABLED,command=mark_as_issued)
    issue_button.grid(row=0, column=1, padx=10)

    #BACK BUTTON
    def go_back():
        from librarian_dashboard import show_librarian_dashboard
        show_librarian_dashboard(window)
    Button(main_frame,text="Back",font=("Arial", 11),bg="#EEEEEE",fg="#222222",width=15,relief="flat",
           cursor="hand2",command=go_back).pack(pady=10)