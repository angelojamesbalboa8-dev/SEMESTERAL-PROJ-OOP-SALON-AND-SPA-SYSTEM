# main.py
import tkinter as tk
from database import setup_database
from gui import SalonManagementSystem

def main():
    setup_database()
    root = tk.Tk()
    app = SalonManagementSystem(root)
    root.mainloop()

if __name__ == "__main__":
    main()