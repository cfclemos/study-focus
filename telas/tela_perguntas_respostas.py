import tkinter as tk
from PIL import Image, ImageTk
from telas.roundedbutton import RoundedButton

class TelaPerguntaResposta(tk.Frame):
    def __init__(self, parent, titulo="", contagem="", texto_pergunta="", alternativas=None, imagem_pergunta=None):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg="#e7e5d7")

        self.grid_columnconfigure(0, weight=3, uniform="a")
        self.grid_columnconfigure(1, weight=2, uniform="a")
        self.grid_rowconfigure(0, weight=1)

        self.frame_direita = tk.Frame(self, bg="#e7e5d7")
        self.frame_direita.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_direita.grid_rowconfigure(0, weight=1)
        self.frame_direita.grid_columnconfigure(0, weight=1)

        self.canvas_foca = tk.Canvas(self.frame_direita, bg="#e7e5d7", highlightthickness=0)
        self.canvas_foca.grid(row=0, column=0, sticky="nsew")

        try:
            self.img_foca_orig = Image.open("imagens/foca_ansiosa.jpg")
        except Exception as e:
            print(f"Erro carregar imagem foca: {e}")
            self.img_foca_orig = None

        self.img_foca_tk = None
        self.canvas_foca.bind("<Configure>", self._resize_foca_image)

        self.frame_esquerda = tk.Frame(self, bg="#e7e5d7")
        self.frame_esquerda.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.frame_esquerda.grid_rowconfigure(1, weight=1)
        self.frame_esquerda.grid_columnconfigure((0, 1), weight=1, uniform="a")

        self.frame_top = tk.Frame(self.frame_esquerda, bg="#e7e5d7")
        self.frame_top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 15))
        self.frame_top.grid_columnconfigure(0, weight=1)
        self.frame_top.grid_columnconfigure(1, weight=1)

        self.frame_cabecalho = tk.Frame(self.frame_top, bg="#e7e5d7")
        self.frame_cabecalho.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.frame_cabecalho.grid_rowconfigure((0, 1, 2), weight=1)
        self.frame_cabecalho.grid_columnconfigure(0, weight=1)

        try:
            logo_img = Image.open("imagens/logo_foca.png")
            base_height = 50
            h_percent = (base_height / logo_img.size[1])
            w_size = int(logo_img.size[0] * h_percent)
            logo_img = logo_img.resize((w_size, base_height), Image.Resampling.LANCZOS)
            self.logo_img_tk = ImageTk.PhotoImage(logo_img)
            self.label_logo = tk.Label(self.frame_cabecalho, image=self.logo_img_tk, bg="#e7e5d7")
        except Exception:
            self.label_logo = tk.Label(self.frame_cabecalho, text="🦦 Foca no Estudo", font=("Arial", 16, "bold"), bg="#e7e5d7")

        self.label_logo.pack(expand=True, fill="both", pady=5)

        self.label_titulo = tk.Label(self.frame_cabecalho, text=titulo, font=("Arial", 28, "bold"), bg="#e7e5d7")
        self.label_titulo.pack(expand=True, fill="both", pady=5)

        self.label_contagem = tk.Label(self.frame_cabecalho, text=f'{contagem}/10', font=("Arial", 22, "bold"), bg="#e7e5d7")
        self.label_contagem.pack(expand=True, fill="both", pady=5)

        self.label_img_pergunta = None
        self.img_pergunta_orig = None
        if imagem_pergunta:
            try:
                self.img_pergunta_orig = Image.open(imagem_pergunta)
                self.label_img_pergunta = tk.Label(self.frame_top, bg="#e7e5d7")
                self.label_img_pergunta.grid(row=0, column=1, sticky="n", padx=(10, 0))
                self.max_img_pergunta_width = 250
                self.max_img_pergunta_height = 250
                self._resize_img_pergunta()
            except Exception as e:
                print(f"Erro carregar imagem da pergunta: {e}")

        self.frame_perguntas = tk.Frame(self.frame_esquerda, bg="#d9d9cd")
        self.frame_perguntas.grid(row=1, column=0, columnspan=2, sticky="nsew")
        self.frame_perguntas.grid_columnconfigure(0, weight=1)
        self.frame_perguntas.grid_rowconfigure(0, weight=1)
        self.frame_perguntas.grid_rowconfigure(1, weight=0)

        self.frame_pergunta = tk.Frame(self.frame_perguntas, bg="#d9d9cd")
        self.frame_pergunta.grid(row=0, column=0, sticky="nsew")
        self.frame_pergunta.grid_columnconfigure(0, weight=1)

        self.canvas_pergunta = tk.Canvas(self.frame_pergunta, bg="#d9d9cd", highlightthickness=0)
        self.scroll_pergunta = tk.Scrollbar(self.frame_pergunta, orient="vertical", command=self.canvas_pergunta.yview)
        self.scroll_pergunta.pack(side="right", fill="y")
        self.canvas_pergunta.pack(side="left", fill="both", expand=True)

        self.pergunta_inner = tk.Frame(self.canvas_pergunta, bg="#d9d9cd")
        self.canvas_pergunta.create_window((0, 0), window=self.pergunta_inner, anchor="nw")
        self.canvas_pergunta.configure(yscrollcommand=self.scroll_pergunta.set)

        def on_pergunta_configure(event):
            self.canvas_pergunta.configure(scrollregion=self.canvas_pergunta.bbox("all"))

        self.pergunta_inner.bind("<Configure>", on_pergunta_configure)

        self.label_pergunta = tk.Label(self.pergunta_inner, text=texto_pergunta, font=("Arial", 18, "bold"),
                                       bg="#d9d9cd", fg="black", wraplength=700, justify="left", anchor="w",
                                       padx=10, pady=10)
        self.label_pergunta.pack(fill="both", expand=True, pady=(10, 25))

        self.frame_botoes = tk.Frame(self.frame_perguntas, bg="#d9d9cd")
        self.frame_botoes.grid(row=1, column=0, sticky="nsew")
        self.frame_botoes.grid_columnconfigure(0, weight=1)

        self.alternativas = alternativas or []
        resposta_esperada = [t for t in self.alternativas if t[3] is True]
        self.botoes = []
        for idx, (letra, texto, comando, resposta) in enumerate(self.alternativas, start=1):
            btn = RoundedButton(self.frame_botoes, text=f"{letra}.  {texto}",
                                command=lambda idx=idx, letra=letra, resposta=resposta: comando(idx, letra, resposta, resposta_esperada[0]),
                                bg="#b78c3c", fg="white", font=("Arial", 16, "bold"), height=70)
            btn.grid(row=idx, column=0, sticky="ew", pady=8)
            self.botoes.append(btn)

        self.frame_perguntas.bind("<Configure>", self._ajustar_wraplength)
        self.frame_top.bind("<Configure>", self._ajustar_wraplength_top)
        self.parent.bind("<Configure>", self._on_resize)

        self._resize_foca_image()

    def _ajustar_wraplength_top(self, event):
        largura = event.width // 2 - 20
        if self.img_pergunta_orig and self.label_img_pergunta:
            self._resize_img_pergunta()

    def _ajustar_wraplength(self, event):
        largura = event.width - 40
        if largura < 100:
            largura = 100
        self.label_pergunta.config(wraplength=largura)
        for btn in self.botoes:
            btn.config(width=largura)

    def _resize_img_pergunta(self):
        if not self.img_pergunta_orig or not self.label_img_pergunta:
            return
        img = self.img_pergunta_orig.copy()
        ratio = min(self.max_img_pergunta_width / img.width, self.max_img_pergunta_height / img.height, 1)
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img = img.resize(new_size, Image.Resampling.LANCZOS)
        self.img_pergunta_tk = ImageTk.PhotoImage(img)
        self.label_img_pergunta.config(image=self.img_pergunta_tk, width=self.max_img_pergunta_width, height=self.max_img_pergunta_height)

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

    def _on_resize(self, event):
        self._resize_foca_image()
        self._resize_img_pergunta()

if __name__ == "__main__":
    def resposta_selecionada(idx, letra, resposta, resposta_correta):
        print(f"Resposta selecionada: {resposta}, Correta: {resposta_correta}")

    root = tk.Tk()
    root.title("Tela Pergunta e Resposta")

    alternativas = [
        ("a", "Resposta A", resposta_selecionada, "A"),
        ("b", "Resposta B", resposta_selecionada, "B"),
        ("c", "Resposta C", resposta_selecionada, "C"),
        ("d", "Resposta D", resposta_selecionada, "D"),
    ]

    tela = TelaPerguntaResposta(root, titulo="Qual é o significado da vida?", contagem="1",
                                texto_pergunta="Essa é a pergunta mais importante de todas. Qual é o significado da vida?",
                                alternativas=alternativas, imagem_pergunta="imagens/pergunta_exemplo.jpg")
    tela.pack(fill="both", expand=True)

    root.geometry("1000x700")
    root.mainloop()
