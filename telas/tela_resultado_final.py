import tkinter as tk
from PIL import Image, ImageTk
from telas.roundedbutton import RoundedButton


class TelaResultadoFinal(tk.Frame):
    def __init__(self, parent, total_acertos=0, comando_voltar=None, comando_salvar=None):
        super().__init__(parent)
        self.parent = parent
        self.comando_voltar = comando_voltar
        self.comando_salvar = comando_salvar
        self.configure(bg="#e7e5d7")

        self.grid_columnconfigure(0, weight=3, uniform="a")
        self.grid_columnconfigure(1, weight=2, uniform="a")
        self.grid_rowconfigure(0, weight=1)

        # === Frame Direita: Imagem da Foca ===
        self.frame_direita = tk.Frame(self, bg="#e7e5d7")
        self.frame_direita.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_direita.grid_rowconfigure(0, weight=1)
        self.frame_direita.grid_columnconfigure(0, weight=1)

        self.canvas_foca = tk.Canvas(self.frame_direita, bg="#e7e5d7", highlightthickness=0)
        self.canvas_foca.grid(row=0, column=0, sticky="nsew")

        self.img_foca_orig = None
        self.img_foca_tk = None
        try:
            self.img_foca_orig = Image.open("imagens/foca_alegre.jpg")
        except Exception as e:
            print(f"Erro ao carregar imagem da foca: {e}")

        self.canvas_foca.bind("<Configure>", self._resize_foca_image)

        # === Frame Esquerda ===
        self.frame_esquerda = tk.Frame(self, bg="#e7e5d7")
        self.frame_esquerda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.frame_esquerda.grid_rowconfigure((0, 1, 2, 3), weight=1)
        self.frame_esquerda.grid_columnconfigure(0, weight=1)

        # 1) Logo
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

        # 2) Resultado
        self.label_resultado = tk.Label(
            self.frame_esquerda,
            text=f"Você acertou {total_acertos} de 10 perguntas!",
            font=("Arial", 24, "bold"),
            bg="#e7e5d7",
            fg="black",
            pady=20
        )
        self.label_resultado.grid(row=1, column=0, sticky="n", pady=(20, 10))

        # 3) Entrada de nome
        self.frame_nome = tk.Frame(self.frame_esquerda, bg="#d9d9cd", relief="flat", borderwidth=0)
        self.frame_nome.grid(row=2, column=0, sticky="ew", padx=40, pady=10)
        self.frame_nome.grid_columnconfigure(0, weight=0)
        self.frame_nome.grid_columnconfigure(1, weight=1)

        self.label_nome = tk.Label(
            self.frame_nome,
            text="Nome:",
            font=("Arial", 20),
            bg="#d9d9cd"
        )
        self.label_nome.grid(row=0, column=0, sticky="w", padx=(10, 10), pady=10)

        self.entry_nome = tk.Entry(
            self.frame_nome,
            font=("Arial", 20),
            bg="white",
            relief="solid",
            borderwidth=2
        )
        self.entry_nome.grid(row=0, column=1, sticky="ew", pady=10, padx=(0, 10))

        # 4) Botões
        self.frame_botoes = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_botoes.grid(row=3, column=0, sticky="n", pady=(10, 40), padx=60)
        self.frame_botoes.grid_columnconfigure(0, weight=1)

        self.btn_salvar = RoundedButton(
            self.frame_botoes,
            text="Salvar no Ranking",
            command=self._executar_salvar,
            bg="#b78c3c",
            fg="white",
            font=("Arial", 18, "bold"),
            height=50
        )
        self.btn_salvar.grid(row=0, column=0, pady=10, sticky="ew")

        self.btn_voltar = RoundedButton(
            self.frame_botoes,
            text="Voltar ao Início",
            command=self.comando_voltar,
            bg="#b78c3c",
            fg="white",
            font=("Arial", 18, "bold"),
            height=50
        )
        self.btn_voltar.grid(row=1, column=0, pady=10, sticky="ew")

    def _executar_salvar(self):
        nome = self.entry_nome.get()
        if self.comando_salvar:
            self.comando_salvar(nome)
        else:
            print(f"Salvar chamado, mas nenhum comando_salvar definido. Nome: {nome}")

    def _resize_foca_image(self, event=None):
        if not self.img_foca_orig:
            return

        canvas_w = self.canvas_foca.winfo_width()
        canvas_h = self.canvas_foca.winfo_height()

        if canvas_w < 10 or canvas_h < 10:
            self.after(100, self._resize_foca_image)
            return

        # Mantém proporção da imagem
        ratio = canvas_h / self.img_foca_orig.height
        new_width = int(self.img_foca_orig.width * ratio)
        img = self.img_foca_orig.resize((new_width, canvas_h), Image.Resampling.LANCZOS)
        self.img_foca_tk = ImageTk.PhotoImage(img)

        self.canvas_foca.delete("all")
        self.canvas_foca.create_image(canvas_w // 2, canvas_h // 2, image=self.img_foca_tk, anchor="center")


# Exemplo de uso:
if __name__ == "__main__":
    def voltar():
        print("Voltar ao início")

    def salvar(nome):
        print(f"Salvar nome no ranking: {nome}")

    root = tk.Tk()
    root.title("Resultado Final")
    tela_resultado = TelaResultadoFinal(root, total_acertos=7, comando_voltar=voltar, comando_salvar=salvar)
    tela_resultado.pack(fill="both", expand=True)
    root.geometry("1000x700")
    root.mainloop()
