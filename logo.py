#tkinter is used for front end

from tkinter import *
from PIL import Image, ImageTk
from role_selection import show_role_selection

def show_logo(window):
    window.state("zoomed")
    width = window.winfo_screenwidth()
    height = window.winfo_screenheight()
    image = Image.open("Logo.png")
    image = image.resize((width, height))
    logo = ImageTk.PhotoImage(image)
    intro_logo = Frame(window, bg="black")
    intro_logo.pack(fill="both", expand=True)

    logo_label = Label(intro_logo,image=logo,bg="black")
    logo_label.image = logo
    logo_label.place(relx=0.5, rely=0.5, anchor="center")

    # After 3 seconds, open role selection
    window.after(3000,lambda :switch_page(window,intro_logo))

def switch_page(window,intro_logo):
    # Remove logo screen
    intro_logo.destroy()
    # Open next page
    show_role_selection(window)