import pymupdf  # PyMuPDF
import tkinter as tk
from tkinter import filedialog
from tkinter import scrolledtext

def draw_white_box_and_text(input_pdf, output_pdf, page_num, rect_coords, text, font_size):
    # Open the document
    doc = pymupdf.open(input_pdf)
    page = doc[page_num]

    # Define the rectangle (x0, y0, x1, y1)
    # Example: fitz.Rect(50, 50, 200, 100)
    rect = pymupdf.Rect(rect_coords)

    # Add the shape to the page
    # color=(1, 1, 1) is white in RGB
    
    page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1), overlay=True)
    lines = text.splitlines()
    y = rect[1]+font_size
    for line in lines:
        page.insert_text((rect[0], y), line, fontsize=font_size, color=(0, 0, 0)) # Black
        y += font_size * 1.2

    # Save the result
    doc.save(output_pdf)
    doc.close()

def has_selection(widget: tk.Misc) -> bool:
  if isinstance(widget, tk.Entry):
    return bool(widget.selection_present())
  if isinstance(widget, tk.Text):  # Covers ScrolledText as well
    return bool(widget.tag_ranges("sel"))
  return False


def delete_selection(widget: tk.Misc) -> None:
  if isinstance(widget, tk.Entry):
    widget.delete(tk.SEL_FIRST, tk.SEL_LAST)
  elif isinstance(widget, tk.Text):
    widget.delete("sel.first", "sel.last")

def paste_into_focused_widget(event: tk.Event) -> None:
  focused_widget = event.widget.winfo_toplevel().focus_get()
  if not isinstance(focused_widget, (tk.Entry, tk.Text)):
    return

  try:
    clipboard_text = focused_widget.clipboard_get()
  except tk.TclError:
    return  # Clipboard is empty or unavailable

  if has_selection(focused_widget):
    delete_selection(focused_widget)

  focused_widget.insert(tk.INSERT, clipboard_text)
  focused_widget.focus_set()

def stamp():
    global file_path

    data = {
        "X": entry_x.get(),
        "Y": entry_y.get(),
        "width": entry_w.get(),
        "height": entry_h.get(),
        "font_size": entry_font.get(),
        "text": text_box.get("1.0", tk.END)
    }
    x = float(data["X"])
    y = float(data["Y"])
    w = float(data["width"])
    h = float(data["height"])
    font_size = float(data["font_size"])
    text = data["text"]
    draw_white_box_and_text(file_path, "gestempelt.pdf", 0, (x,y,x+w,y+h), text, font_size)

defaults = {
    "X": "44",
    "Y": "141",
    "Breite": "134",
    "Höhe": "41",
    "Schriftgröße": "7"
}

root = tk.Tk()
root.title("PDF Stempeln")
root.geometry("400x500")

file_path = filedialog.askopenfilename(parent=root)

root.focus_force()

# 1. Create a frame for the numeric inputs
input_frame = tk.Frame(root, padx=20, pady=20)
input_frame.pack(fill="x")

# Define the labels and create entries
entries = {}

for i, (field, default_value) in enumerate(defaults.items()):
    tk.Label(input_frame, text=f"{field}:").grid(row=i, column=0, sticky="w", pady=5)
    entry = tk.Entry(input_frame)
    entry.insert(0, default_value)
    entry.grid(row=i, column=1, sticky="ew", padx=10)
    entries[field] = entry

# Assigning entries to specific variables for easy access later
entry_x, entry_y, entry_w, entry_h, entry_font = entries.values()

# 2. Multi-line Textbox
tk.Label(root, text="Text:").pack(anchor="w", padx=20)
text_box = scrolledtext.ScrolledText(root, width=40, height=10)
text_box.pack(padx=20, pady=5, fill="both", expand=True)

# 3. Submit Button
submit_btn = tk.Button(root, text="Stempeln", command=stamp)
submit_btn.pack(pady=20)

for button in ("<Button-3>", "<Button-2>"):
  root.bind(button, paste_into_focused_widget)

root.mainloop()

