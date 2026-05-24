import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
import os, sys
from datetime import datetime

class myNotepad:
    def __init__(self, root):
        self.root = root
        self.root.geometry("800x600")
        self.root.title("Untitled - Notepad")

        # using empty string instead of None because I always mess up "if filepath is None"
        self.current_file = ""

        # ui setup
        self.textArea = tk.Text(self.root, undo=True, font=("Consolas", 11))

        # I hate configuring grid weights so I'm just using pack for the main area
        self.scroll = tk.Scrollbar(self.root)
        self.scroll.pack(side="right", fill="y")
        self.textArea.pack(expand=True, fill="both")

        self.scroll.config(command=self.textArea.yview)
        self.textArea.config(yscrollcommand=self.scroll.set)

        self.setup_menu()

        # bindings
        self.root.bind("<Control-s>", lambda e: self.save_file())
        # root.bind("<Control-f>", lambda e: self.showFind()) # TODO: fix this, it triggers twice

    def setup_menu(self):
        menubar = tk.Menu(self.root)

        # FILE MENU
        fileMenu = tk.Menu(menubar, tearoff=0)
        fileMenu.add_command(label="New", command=self.new_file)
        fileMenu.add_command(label="Open", command=self.openFile)
        fileMenu.add_command(label="Save", command=self.save_file)
        fileMenu.add_command(label="Save As...", command=self.saveAs)
        fileMenu.add_separator()
        fileMenu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=fileMenu)

        # EDIT MENU
        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", command=self.textArea.edit_undo)
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=lambda: self.textArea.event_generate("<<Cut>>"))
        edit_menu.add_command(label="Copy", command=lambda: self.textArea.event_generate("<<Copy>>"))
        edit_menu.add_command(label="Paste", command=lambda: self.textArea.event_generate("<<Paste>>"))
        edit_menu.add_separator()
        edit_menu.add_command(label="Find...", command=self.showFind)
        edit_menu.add_command(label="Time/Date", command=self.insert_time)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        self.root.config(menu=menubar)

    def new_file(self):
        # TODO: prompt to save existing work first
        self.textArea.delete(1.0, tk.END)
        self.current_file = ""
        self.root.title("Untitled - Notepad")

    def openFile(self):
        filepath = filedialog.askopenfilename(defaultextension=".txt",
                                            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if not filepath:
            return

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
            self.textArea.delete(1.0, tk.END)
            self.textArea.insert(1.0, text)
            self.current_file = filepath
            self.root.title(os.path.basename(filepath) + " - Notepad")
        except Exception as e:
            # print("error loading file:", e)
            messagebox.showerror("Error", f"Couldnt open file {filepath}")

    def save_file(self):
        if self.current_file == "":
            self.saveAs()
        else:
            self.actually_write(self.current_file)

    def saveAs(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt",
                                          filetypes=[("Text Files", "*.txt")])
        if path:
            self.current_file = path
            self.actually_write(path)
            self.root.title(os.path.basename(path) + " - Notepad")

    def actually_write(self, path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                # end-1c strips the newline tkinter forces
                text = self.textArea.get("1.0", "end-1c")
                f.write(text)
        except Exception as e:
            print("save failed:", e)

    def insert_time(self):
        # just using basic strftime, no idea how to remove the leading zero properly
        dt = datetime.now().strftime("%H:%M %m/%d/%Y")
        self.textArea.insert(tk.INSERT, dt)

    def showFind(self):

        fw = tk.Toplevel(self.root)
        fw.title("Find")
        fw.geometry("300x100")
        fw.transient(self.root)

        tk.Label(fw, text="Find what:").place(x=10, y=15)
        search_box = tk.Entry(fw, width=25)
        search_box.place(x=80, y=15)
        search_box.focus()

        def do_search():
            term = search_box.get()
            if not term: return

            start_pos = self.textArea.index(tk.INSERT)
            pos = self.textArea.search(term, start_pos, stopindex=tk.END, nocase=True)

            if pos:
                end_pos = f"{pos}+{len(term)}c"
                self.textArea.tag_remove("sel", "1.0", tk.END)
                self.textArea.tag_add("sel", pos, end_pos)
                self.textArea.mark_set(tk.INSERT, end_pos)
                self.textArea.see(pos)
            else:
                # try from top
                # TODO: add a "wrap around" checkbox, right now it just forces it
                pos = self.textArea.search(term, "1.0", stopindex=tk.END, nocase=True)
                if pos:
                    end_pos = f"{pos}+{len(term)}c"
                    self.textArea.tag_remove("sel", "1.0", tk.END)
                    self.textArea.tag_add("sel", pos, end_pos)
                    self.textArea.mark_set(tk.INSERT, end_pos)
                    self.textArea.see(pos)
                else:
                    messagebox.showinfo("Notepad", f"Cannot find '{term}'")

        btn = tk.Button(fw, text="Find Next", command=do_search)
        btn.place(x=200, y=50)

if __name__ == "__main__":
    root = tk.Tk()
    app = myNotepad(root)

    # testing file open
    # app.current_file = "test.txt"
    # app.actually_write("test.txt")

    root.mainloop()