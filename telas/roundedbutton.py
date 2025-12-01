import tkinter as tk
from tkinter import font as tkfont
from colorsys import rgb_to_hls, hls_to_rgb


def darken_color(hex_color, factor=0.1):
    hex_color = hex_color.lstrip("#")
    r, g, b = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    h, l, s = rgb_to_hls(r, g, b)
    l = max(0, l - factor)
    r, g, b = hls_to_rgb(h, l, s)
    return f"#{int(r*255):02x}{int(g*255):02x}{int(b*255):02x}"


class RoundedButton(tk.Canvas):
    def __init__(self, master, text, command=None, command_args=None, radius=15,
                 bg="#b78c3c", fg="white", font=("Arial", 14, "bold"),
                 padding_x=20, padding_y=10, min_width=100, **kwargs):
        super().__init__(master, highlightthickness=0, bg=master["bg"], **kwargs)
        self.command = command
        self.command_args = command_args or ()
        self.radius = radius
        self.bg_default = bg
        self.bg_hover = darken_color(bg, 0.07)
        self.bg_pressed = darken_color(bg, 0.15)
        self.current_bg = self.bg_default
        self.fg = fg
        self.font_tuple = font
        self.font = tkfont.Font(font=font)
        self.text = text
        self.padding_x = padding_x
        self.padding_y = padding_y
        self.min_width = min_width  # largura mínima do botão

        self.pressed = False

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

        self.bind("<Configure>", self._on_configure)

        self._lines = []
        self._line_height = self.font.metrics("linespace")

    def _on_configure(self, event):
        width = max(event.width, self.min_width)
        self._resize_to_text(width)
        self._draw()

    def _resize_to_text(self, width):
        max_text_width = width - 2 * self.padding_x
        words = self.text.split()
        lines = []
        current_line = ""
        for word in words:
            test_line = f"{current_line} {word}".strip()
            if self.font.measure(test_line) <= max_text_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        text_height = self._line_height * len(lines)
        height = text_height + 2 * self.padding_y
        height = max(height, 2 * self.radius + 20)

        # Ajusta altura do canvas dinamicamente, largura deixamos controlar pelo pack
        self.config(height=height)

        self._lines = lines
        self._width = width
        self._height = height

    def _draw(self):
        self.delete("all")
        width = self._width
        height = self._height
        r = self.radius
        bg = self.current_bg

        # Desenha cantos arredondados
        self.create_arc((0, 0, 2*r, 2*r), start=90, extent=90, fill=bg, outline=bg)
        self.create_arc((width-2*r, 0, width, 2*r), start=0, extent=90, fill=bg, outline=bg)
        self.create_arc((0, height-2*r, 2*r, height), start=180, extent=90, fill=bg, outline=bg)
        self.create_arc((width-2*r, height-2*r, width, height), start=270, extent=90, fill=bg, outline=bg)
        self.create_rectangle((r, 0, width - r, height), fill=bg, outline=bg)
        self.create_rectangle((0, r, width, height - r), fill=bg, outline=bg)

        # Desenha as linhas de texto centralizadas horizontalmente
        total_text_height = self._line_height * len(self._lines)
        y_start = (height - total_text_height) // 2
        for i, line in enumerate(self._lines):
            self.create_text(width // 2, y_start + i * self._line_height + self._line_height // 2,
                             text=line, fill=self.fg, font=self.font_tuple)

    def _on_enter(self, event):
        self.current_bg = self.bg_hover
        self.config(cursor="hand2")
        self._draw()

    def _on_leave(self, event):
        self.current_bg = self.bg_default
        self.config(cursor="")
        self._draw()

    def _on_press(self, event):
        self.pressed = True
        self.current_bg = self.bg_pressed
        self._draw()

    def _on_release(self, event=None):
        if self.pressed:
            self.pressed = False
            self.current_bg = self.bg_hover
            self._draw()

            if self.command:
                try:
                    self.command(*self.command_args)
                except Exception as e:
                    print(f"Erro ao executar comando: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    root.geometry("400x200")

    def btn_click():
        print("Botão clicado!")

    texto_longo = "Clique aqui para executar uma ação muito importante e que pode ser longa demais para uma linha só."

    btn = RoundedButton(root, text=texto_longo, command=btn_click, min_width=150)
    btn.pack(fill="x", padx=20, pady=20)

    root.mainloop()
