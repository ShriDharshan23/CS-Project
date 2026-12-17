
import csv
from pathlib import Path
from datetime import datetime
import os

BOOKS_FILE = Path(__file__).with_name("books.csv")
STORYBOOKS_FILE = Path(__file__).with_name("story_books.csv")
RESERVATIONS_FILE = Path(__file__).with_name("reservations.csv")
BOOK_FIELDS = ["class", "book code", "subject","book_name", "publisher", "quantity"]

RESERVATION_FIELDS = ["token", "date_time", "student_name","class", "section", "book_type","book code", "book_name",
                      "publisher", "subject", "quantity", "status"]

def create_csv_files():
    if not BOOKS_FILE.exists():
        with open(BOOKS_FILE, "w", newline="", encoding="utf-8-sig") as f:
            csv.DictWriter(f, fieldnames=BOOK_FIELDS).writeheader()

    if not RESERVATIONS_FILE.exists():
        with open(RESERVATIONS_FILE, "w", newline="", encoding="utf-8-sig") as f:
            csv.DictWriter(f, fieldnames=RESERVATION_FIELDS).writeheader()
    else:
        migrate_reservations()

def migrate_reservations():
    with open(RESERVATIONS_FILE, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        old_rows = list(reader)
        old_fields = reader.fieldnames or []
    if all(field in old_fields for field in RESERVATION_FIELDS):
        return
    with open(RESERVATIONS_FILE, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=RESERVATION_FIELDS)
        writer.writeheader()
        for row in old_rows:
            writer.writerow({field: row.get(field, "")for field in RESERVATION_FIELDS})

# GUIDEBOOK FUNCTIONS
def load_books():
    create_csv_files()
    with open(BOOKS_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def get_books(selected_class, selected_subject=None):
    all_books = load_books()
    matching_books = []
    selected_class = str(selected_class).strip().casefold()
    selected_class = selected_class.replace("class ", "")
    for book in all_books:
        csv_class = str(book.get("class", "")).strip().casefold()
        csv_class = csv_class.replace("class ", "")
        if csv_class != selected_class:
            continue
        if selected_subject is not None:
            csv_subject = str(book.get("subject", "")).strip().casefold()
            if csv_subject != selected_subject.strip().casefold():
                continue
        matching_books.append(book)

    return matching_books

#STORYBOOK FUNCTIONS

def read_storybooks():
    if not STORYBOOKS_FILE.exists():
        raise FileNotFoundError("story_books.csv was not found. ""Place it in the same folder as database.py.")

    with open(STORYBOOKS_FILE, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        result = []
        for row in reader:
            normalized = {str(k).strip().casefold(): str(v or "").strip()for k, v in row.items() if k is not None}
            result.append({
                "book code": normalized.get("book code", ""),
                "book_name": normalized.get(
                    "book name",
                    normalized.get("bookname", "")
                ),
                "author": normalized.get("author", ""),
                "main core": normalized.get("main core", ""),
                "quantity": normalized.get(
                    "quantity",
                    normalized.get("quantitiy", "0")
                )})
        return result

def save_storybooks(all_books):
    with open(STORYBOOKS_FILE, "r", newline="", encoding="utf-8-sig") as f:
        original_headers = next(csv.reader(f), [])
    temp_file = STORYBOOKS_FILE.with_name("storybooks_temp.csv")
    with open(temp_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=original_headers)
        writer.writeheader()
        for book in all_books:
            values = {
                "book code": book.get("book code", ""),
                "book name": book.get("book_name", ""),
                "bookname": book.get("book_name", ""),
                "author": book.get("author", ""),
                "main core": book.get("main core", ""),
                "quantity": book.get("quantity", "0"),
                "quantitiy": book.get("quantity", "0")
            }
            writer.writerow({header: values.get(header.strip().casefold(), "")for header in original_headers})
    os.replace(temp_file, STORYBOOKS_FILE)

#RESERVATION STOCK UPDATE
def reserve_cart(cart, student_class):
    all_guides = load_books()
    all_stories = read_storybooks()
    guide_updates = {}
    story_updates = {}
    for item in cart:
        try:
            requested = int(item.get("quantity", 0))
        except (ValueError, TypeError):
            return False, "Invalid selected quantity."
        if requested < 1:
            return False, "Selected quantity must be at least one."
        category = str(item.get("category", "")).strip().casefold()

        # STORYBOOK RESERVATION
        if category in ("story book", "storybook", "story books"):
            selected_name = str(item.get("book_name", "")).strip().casefold()
            selected_code = str(item.get("book code", "")).strip().casefold()
            matches = []
            for i, book in enumerate(all_stories):
                csv_name = str(book.get("book_name", "")).strip().casefold()
                csv_code = str(book.get("book code", "")).strip().casefold()

                # Book name is used as the main identifier.
                # Book code is checked only when both codes are filled.
                if csv_name == selected_name:
                    if selected_code and csv_code and selected_code != csv_code:
                        continue
                    matches.append((i, book))
            if not matches:
                return False, f"Storybook not found: {item.get('book_name', '')}"
            index, book = matches[0]
            if index in story_updates:
                available = story_updates[index]
            else:
                try:
                    available = int(book.get("quantity", 0))
                except (ValueError, TypeError):
                    return False, "Invalid storybook stock quantity."
            if requested > available:
                return False, (f"Not enough copies of {item['book_name']}. "f"Only {available} available.")
            story_updates[index] = available - requested
        # GUIDEBOOK RESERVATION
        else:
            matches = [(i, book)
                for i, book in enumerate(all_guides)
                if (
                    str(book.get("class", "")).strip().casefold().replace("class ", "")
                    == str(student_class).strip().casefold().replace("class ", "")
                    and str(book.get("book_name", "")).strip().casefold()
                    == str(item.get("book_name", "")).strip().casefold()
                    and str(book.get("subject", "")).strip().casefold()
                    == str(item.get("subject", "")).strip().casefold()
                    and str(book.get("publisher", "")).strip().casefold()
                    == str(item.get("publisher", "")).strip().casefold()
                    and str(book.get("book code", "")).strip().casefold()
                    == str(item.get("book code", "")).strip().casefold()
                )]
            if not matches:
                return False, f"Guide not found: {item.get('book_name', '')}"
            index, book = matches[0]
            if index in guide_updates:
                available = guide_updates[index]
            else:
                try:
                    available = int(book.get("quantity", 0))
                except (ValueError, TypeError):
                    return False, "Invalid guide stock quantity."

            if requested > available:
                return False, (f"Not enough copies of {item['book_name']}. "f"Only {available} available.")
            guide_updates[index] = available - requested

    for index, quantity in guide_updates.items():
        all_guides[index]["quantity"] = str(quantity)
    # Update storybook quantities.
    for index, quantity in story_updates.items():
        all_stories[index]["quantity"] = str(quantity)

    # Save guidebooks.
    if guide_updates:
        temp_file = BOOKS_FILE.with_name("books_temp.csv")
        with open(temp_file, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=BOOK_FIELDS)
            writer.writeheader()
            writer.writerows(all_guides)
        os.replace(temp_file, BOOKS_FILE)

    if story_updates:
        save_storybooks(all_stories)
    return True, "Stock updated successfully."


#SAVE RESERVATION DETAILS

def append_reservations(token, student_name, student_class,student_section, cart):
    create_csv_files()
    with open(RESERVATIONS_FILE, "a", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=RESERVATION_FIELDS)
        for item in cart:
            writer.writerow({
                "token": token,
                "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "student_name": student_name,
                "class": student_class,
                "section": student_section,
                "book_type": item.get("category", "Guide"),
                "book code": item.get("book code", ""),
                "book_name": item.get("book_name", ""),
                "publisher": item.get("publisher", ""),
                "subject": item.get("subject", ""),
                "quantity": item.get("quantity", 1),
                "status": "Reserved"
            })

#CONFIRM RESERVATION
def confirm_reservation(token, student_name, student_class,student_section, cart):
    if not cart:
        return False, "Your reservation cart is empty."
    # Check and update stock.
    success, message = reserve_cart(cart, student_class)
    if not success:
        return False, message
    try:
        append_reservations(token,student_name,student_class,student_section,cart)
    except Exception as error:
        return False, f"Unable to save reservation: {error}"
    return True, "Reservation completed successfully."