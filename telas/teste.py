import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Teste de Fonte Corrigida")
root.geometry("900x700")
root.tk.call('tk', 'scaling', 3.0)  # escalar manualmente para HiDPI
root.configure(bg="#e7e5d7")

frame = tk.Frame(root, bg="#e7e5d7")
frame.pack(fill="both", expand=True, padx=30, pady=30)
frame.columnconfigure(0, weight=1)

# Título
tk.Label(
    frame,
    text="Título GRANDE",
    font=("DejaVu Sans", 36, "bold"),
    bg="#e7e5d7"
).grid(row=0, column=0, sticky="we", pady=(0, 20))

# Pergunta
tk.Label(
    frame,
    text="Esta é uma pergunta longa que deve quebrar automaticamente com fonte grande.",
    font=("DejaVu Sans", 26, "bold"),
    wraplength=850,
    justify="left",
    bg="#d9d9cd",
    padx=15,
    pady=15
).grid(row=1, column=0, sticky="we", pady=10)

# Resposta (botão com fonte grande)
tk.Button(
    frame,
    text="A. Esta é uma alternativa longa que precisa quebrar corretamente dentro do botão.",
    font=("DejaVu Sans", 22, "bold"),
    wraplength=820,
    justify="left",
    bg="#b78c3c",
    fg="white",
    activebackground="#a07b32",
    padx=20,
    pady=15
).grid(row=2, column=0, sticky="we", pady=10)

root.mainloop()
