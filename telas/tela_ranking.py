import tkinter as tk
from PIL import Image, ImageTk
from telas.roundedbutton import RoundedButton


class TelaRanking(tk.Frame):
    def __init__(self, parent, ranking, comando_voltar):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg="#e7e5d7")

        self.grid_columnconfigure(0, weight=3, uniform="a")
        self.grid_columnconfigure(1, weight=2, uniform="a")
        self.grid_rowconfigure(0, weight=1)

        # Frame Direita (imagem foca)
        self.frame_direita = tk.Frame(self, bg="#e7e5d7")
        self.frame_direita.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_direita.grid_rowconfigure(0, weight=1)
        self.frame_direita.grid_columnconfigure(0, weight=1)

        self.canvas_foca = tk.Canvas(self.frame_direita, bg="#e7e5d7", highlightthickness=0)
        self.canvas_foca.grid(row=0, column=0, sticky="nsew")

        try:
            self.img_foca_orig = Image.open("imagens/foca_alegre.jpg")
        except Exception as e:
            print(f"Erro carregar imagem foca: {e}")
            self.img_foca_orig = None

        self.img_foca_tk = None
        self.canvas_foca.bind("<Configure>", self._resize_foca_image)

        # Frame Esquerda
        self.frame_esquerda = tk.Frame(self, bg="#e7e5d7")
        self.frame_esquerda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.frame_esquerda.grid_rowconfigure(1, weight=1)
        self.frame_esquerda.grid_columnconfigure(0, weight=1)

        # Bloco 1: Logo centralizado horizontalmente
        self.frame_logo = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_logo.grid(row=0, column=0, sticky="n", pady=(0, 30))
        try:
            logo_img = Image.open("imagens/logo_foca.png")
            base_height = 80
            h_percent = (base_height / logo_img.size[1])
            w_size = int(logo_img.size[0] * h_percent)
            logo_img = logo_img.resize((w_size, base_height), Image.Resampling.LANCZOS)
            self.logo_img_tk = ImageTk.PhotoImage(logo_img)
            self.label_logo = tk.Label(self.frame_logo, image=self.logo_img_tk, bg="#e7e5d7")
        except Exception:
            self.label_logo = tk.Label(self.frame_logo, text="🦦 Foca no Estudo",
                                       font=("Arial", 20, "bold"), bg="#e7e5d7")
        self.label_logo.pack()

        # Bloco 2: Ranking
        self.frame_ranking = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_ranking.grid(row=1, column=0, sticky="nsew")
        self.frame_ranking.grid_rowconfigure(1, weight=1)
        self.frame_ranking.grid_columnconfigure(0, weight=1)

        # Título "Ranking" centralizado
        self.label_ranking = tk.Label(
            self.frame_ranking,
            text="Ranking",
            font=("Arial", 28, "bold"),
            bg="#e7e5d7"
        )
        self.label_ranking.grid(row=0, column=0, pady=(0, 10))

        # Frame para lista com scroll
        self.frame_lista = tk.Frame(self.frame_ranking, bg="#e7e5d7")
        self.frame_lista.grid(row=1, column=0, sticky="nsew")
        self.frame_lista.grid_rowconfigure(0, weight=1)
        self.frame_lista.grid_columnconfigure(0, weight=1)

        self.canvas_lista = tk.Canvas(self.frame_lista, bg="#e7e5d7", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.frame_lista, orient="vertical", command=self.canvas_lista.yview)

        self.scrollable_frame = tk.Frame(self.canvas_lista, bg="#e7e5d7")

        def on_frame_configure(event):
            self.canvas_lista.configure(scrollregion=self.canvas_lista.bbox("all"))
            canvas_width = self.canvas_lista.winfo_width()
            self.canvas_lista.itemconfig(self.window_id, width=canvas_width)

        self.scrollable_frame.bind("<Configure>", on_frame_configure)

        self.window_id = self.canvas_lista.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        self.canvas_lista.configure(yscrollcommand=self.scrollbar.set)

        # Layout do canvas e scrollbar grudados no limite com frame direito
        self.canvas_lista.grid(row=0, column=0, sticky="nsew")
        self.scrollbar.grid(row=0, column=1, sticky="ns")

        self.frame_lista.grid_columnconfigure(0, weight=1)
        self.frame_lista.grid_rowconfigure(0, weight=1)

        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        # Itens do ranking centralizados com espaçamento lateral
        for i, (pos, nome, pontos) in enumerate(ranking):
            frame_item = tk.Frame(self.scrollable_frame, bg="#d9d9cd", relief="ridge", borderwidth=2, pady=5, padx=10)
            frame_item.grid(row=i, column=0, sticky="ew", pady=3, padx=100)
            frame_item.grid_columnconfigure(1, weight=1)

            label_pos = tk.Label(frame_item, text=f"{pos}", font=("Arial", 16, "bold"), bg="#d9d9cd", width=4)
            label_pos.grid(row=0, column=0, sticky="w")

            label_nome = tk.Label(frame_item, text=nome, font=("Arial", 16), bg="#d9d9cd")
            label_nome.grid(row=0, column=1, sticky="w")

            label_pontos = tk.Label(frame_item, text=f"{pontos} pts", font=("Arial", 16), bg="#d9d9cd", width=10, anchor="e")
            label_pontos.grid(row=0, column=2, sticky="e")

        # Botão voltar RoundedButton
        self.frame_botoes = tk.Frame(self.frame_ranking, bg="#e7e5d7")
        self.frame_botoes.grid(row=2, column=0, pady=(20, 0))

        self.btn_voltar = RoundedButton(
            self.frame_botoes,
            text="Voltar ao Início",
            command=comando_voltar,
            bg="#b78c3c",
            fg="white",
            font=("Arial", 18, "bold"),
            height=50,
            width=200,
        )
        self.btn_voltar.pack()

        # Ajuste inicial do scroll para corrigir problema de exibição
        self.after(100, self._ajustar_largura_inicial)

        self._resize_foca_image()

    def _ajustar_largura_inicial(self):
        canvas_width = self.canvas_lista.winfo_width()
        if canvas_width > 1:
            self.canvas_lista.itemconfig(self.window_id, width=canvas_width)
        else:
            self.after(100, self._ajustar_largura_inicial)

    def _resize_foca_image(self, event=None):
        if not self.img_foca_orig:
            return

        canvas_w = self.canvas_foca.winfo_width()
        canvas_h = self.canvas_foca.winfo_height()
        if canvas_w < 10 or canvas_h < 10:
            self.after(100, self._resize_foca_image)
            return

        new_height = canvas_h
        ratio = new_height / self.img_foca_orig.height
        new_width = int(self.img_foca_orig.width * ratio)

        img = self.img_foca_orig.resize((new_width, new_height), Image.Resampling.LANCZOS)
        self.img_foca_tk = ImageTk.PhotoImage(img)

        self.canvas_foca.delete("all")
        x = canvas_w // 2
        y = canvas_h // 2
        self.canvas_foca.create_image(x, y, image=self.img_foca_tk, anchor="center")


# Exemplo de uso:
if __name__ == "__main__":
    def voltar():
        print("Voltar ao início")

    ranking_exemplo = [
        (1, "Ana", 98),
        (2, "Bruno", 90),
        (3, "Carlos", 85),
        (4, "Diana", 80),
        (5, "Eduardo", 75),
        (6, "Fernanda", 70),
        (7, "Gabriel", 65),
        (8, "Helena", 60),
        (9, "Igor", 55),
        (10, "Julia", 50),
    ]

    root = tk.Tk()
    root.title("Ranking")
    tela_ranking = TelaRanking(root, ranking_exemplo, comando_voltar=voltar)
    tela_ranking.pack(fill="both", expand=True)
    root.geometry("1000x700")
    root.mainloop()
