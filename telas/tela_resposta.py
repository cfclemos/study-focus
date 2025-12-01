import tkinter as tk
from PIL import Image, ImageTk
from telas.roundedbutton import RoundedButton

class TelaRespostas(tk.Frame):
    def __init__(self, parent, titulo="", contagem="", acertou=False,
                 letra_correta="", descricao_correta="", proxima_callback=None):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg="#e7e5d7")

        self.grid_columnconfigure(0, weight=3, uniform="a")
        self.grid_columnconfigure(1, weight=2, uniform="a")
        self.grid_rowconfigure(0, weight=1)

        # Frame direita (imagem foca alegre/triste)
        self.frame_direita = tk.Frame(self, bg="#e7e5d7")
        self.frame_direita.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_direita.grid_rowconfigure(0, weight=1)
        self.frame_direita.grid_columnconfigure(0, weight=1)

        self.canvas_foca = tk.Canvas(self.frame_direita, bg="#e7e5d7", highlightthickness=0)
        self.canvas_foca.grid(row=0, column=0, sticky="nsew")

        imagem_foca = "imagens/foca_alegre.jpg" if acertou else "imagens/foca_triste.jpg"
        try:
            self.img_foca_orig = Image.open(imagem_foca)
        except Exception as e:
            print(f"Erro ao carregar imagem foca: {e}")
            self.img_foca_orig = None

        self.img_foca_tk = None
        self.canvas_foca.bind("<Configure>", self._resize_foca_image)

        # Frame esquerda
        self.frame_esquerda = tk.Frame(self, bg="#e7e5d7")
        self.frame_esquerda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.frame_esquerda.grid_rowconfigure(1, weight=1)
        self.frame_esquerda.grid_columnconfigure(0, weight=1)

        # Cabeçalho
        self.frame_cabecalho = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_cabecalho.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        self.frame_cabecalho.grid_rowconfigure((0, 1, 2), weight=1)
        self.frame_cabecalho.grid_columnconfigure(0, weight=1)

        try:
            logo_img = Image.open("imagens/logo_foca.png")
            base_height = 50
            h_percent = base_height / logo_img.size[1]
            w_size = int(logo_img.size[0] * h_percent)
            logo_img = logo_img.resize((w_size, base_height), Image.Resampling.LANCZOS)
            self.logo_img_tk = ImageTk.PhotoImage(logo_img)
            self.label_logo = tk.Label(self.frame_cabecalho, image=self.logo_img_tk, bg="#e7e5d7")
        except Exception:
            self.label_logo = tk.Label(self.frame_cabecalho, text="🦦 Foca no Estudo",
                                       font=("Arial", 16, "bold"), bg="#e7e5d7")

        self.label_logo.pack(expand=True, fill="both", pady=5)

        self.label_titulo = tk.Label(self.frame_cabecalho, text=titulo,
                                     font=("Arial", 28, "bold"), bg="#e7e5d7")
        self.label_titulo.pack(expand=True, fill="both", pady=5)

        self.label_contagem = tk.Label(self.frame_cabecalho, text=f'{contagem}/10',
                                       font=("Arial", 22, "bold"), bg="#e7e5d7")
        self.label_contagem.pack(expand=True, fill="both", pady=5)

        # Bloco resultado
        self.frame_resultado = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_resultado.grid(row=1, column=0, sticky="nsew")
        self.frame_resultado.grid_columnconfigure(0, weight=1)

        msg = "Você acertou!" if acertou else "Infelizmente não foi dessa vez..."
        self.label_resultado = tk.Label(
            self.frame_resultado, text=msg,
            font=("Arial", 24, "bold"),
            bg="#e7e5d7", fg="black",
            pady=20
        )
        self.label_resultado.grid(row=0, column=0, sticky="ew", padx=10)

        # Resposta correta
        self.frame_resposta_correta = tk.Frame(self.frame_resultado, bg="#c3c3b5")
        self.frame_resposta_correta.grid(row=1, column=0, sticky="ew", padx=20, pady=10)

        resposta_texto = f"Resposta esperada: letra {letra_correta}.\n\n{descricao_correta}"
        self.label_resposta = tk.Label(
            self.frame_resposta_correta, text=resposta_texto,
            font=("Arial", 20, 'bold'),
            bg="#c3c3b5", fg="black",
            wraplength=700, justify="left",
            anchor="w", padx=15, pady=15
        )
        self.label_resposta.pack(fill="both", expand=True)

        # Botão próxima
        self.botao_proxima = RoundedButton(
            self.frame_resultado,
            text="Próxima pergunta",
            command=proxima_callback,
            bg="#b78c3c",
            fg="white",
            font=("Arial", 20, "bold"),
            height=50
        )
        self.botao_proxima.grid(row=2, column=0, pady=30, padx=100, sticky="ew")

        # VINCULAÇÃO DO REDIMENSIONAMENTO COM UNBIND FUTURO
        self._bind_id = self.parent.bind("<Configure>", self._on_resize)
        self._resize_foca_image()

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
        self.canvas_foca.create_image(canvas_w // 2, canvas_h // 2, image=self.img_foca_tk, anchor="center")

    def _on_resize(self, event):
        self._resize_foca_image()

    def destroy(self):
        # REMOVER O BIND AO DESTRUIR A TELA
        if hasattr(self, "_bind_id"):
            self.parent.unbind("<Configure>", self._bind_id)
        super().destroy()


if __name__ == "__main__":
    def ir_para_proxima():
        print("Avançar para a próxima pergunta...")

    root = tk.Tk()
    root.title("Resultado da Pergunta")

    tela = TelaRespostas(
        root,
        titulo="Resultado da Questão",
        contagem="1",
        acertou=False,
        letra_correta="D",
        descricao_correta="A resposta correta aborda todos os pontos discutidos na pergunta.",
        proxima_callback=ir_para_proxima
    )
    tela.pack(fill="both", expand=True)

    root.geometry("1000x700")
    root.mainloop()
