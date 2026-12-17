from tkinter import *
from logo import show_logo
# Main window
window = Tk()

window.title("Qnickway")
window.resizable(False, False)
window.configure(bg="white")

# Open logo page first
show_logo(window)
window.mainloop()