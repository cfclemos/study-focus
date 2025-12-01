import tkinter as tk
from PIL import Image, ImageTk

class TelaInicial(tk.Frame):
    def __init__(self, parent, controller=None):
        super().__init__(parent)
        self.controller = controller
        self.root = parent

        self.cor_fundo = "#e7e5d7"
        self.configure(bg=self.cor_fundo)

        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.rowconfigure(0, weight=1)

        # Frame da esquerda
        self.esquerda = tk.Frame(self, bg=self.cor_fundo)
        self.esquerda.grid(row=0, column=0, sticky="nswe", padx=(20, 10), pady=20)
        self.esquerda.columnconfigure(0, weight=1)
        self.esquerda.rowconfigure(0, weight=1)

        self.menu_frame = tk.Frame(self.esquerda, bg=self.cor_fundo)
        self.menu_frame.grid(row=0, column=0)
        self.menu_frame.columnconfigure(0, weight=1)

        # Logo
        self.logo_img_original = Image.open("imagens/logo_foca.png")
        self.logo_img_tk = None
        self.label_logo = tk.Label(self.menu_frame, bg=self.cor_fundo)
        self.label_logo.grid(row=0, column=0, pady=(0, 40))

        # Bind redimensionamento do menu esquerdo
        self.esquerda.bind("<Configure>", lambda e: self.redimensionar_logo())

        # Botões com imagens
        botoes_info = [
            ("imagens/btn_ciencia.png", lambda: parent.gerar_perguntas('Ciência')),
            ("imagens/btn_historia.png", lambda: parent.gerar_perguntas('História')),
            ("imagens/btn_saude.png", lambda: parent.gerar_perguntas('Saúde')),
            ("imagens/btn_literatura.png", lambda: parent.gerar_perguntas('Literatura')),
            ("imagens/btn_ma.png", lambda: parent.gerar_perguntas('Meio Ambiente')),
            ("imagens/btn_arte.png", lambda: parent.gerar_perguntas('Arte')),
            ("imagens/btn_ranking.png", lambda: parent.mostrar_tela("TelaRanking")),
            ("imagens/btn_sair.png", self.quit)
        ]

        self.botoes_imgs = []
        for i, (caminho_img, comando) in enumerate(botoes_info, start=1):
            img = Image.open(caminho_img)
            img_tk = ImageTk.PhotoImage(img)
            self.botoes_imgs.append(img_tk)
            btn = tk.Button(self.menu_frame, image=img_tk, command=comando,
                            bg=self.cor_fundo, bd=0, highlightthickness=0, activebackground=self.cor_fundo)
            btn.grid(row=i, column=0, pady=10)

        # Frame da direita
        self.direita = tk.Frame(self, bg=self.cor_fundo)
        self.direita.grid(row=0, column=1, sticky="ns")
        self.direita.rowconfigure(0, weight=1)
        self.direita.columnconfigure(0, weight=1)

        try:
            self.imagem_original = Image.open("imagens/foca_alegre.jpg")
            self.imagem_tk = None
            self.label_img = tk.Label(self.direita, bg=self.cor_fundo, anchor='ne')
            self.label_img.grid(row=0, column=0, sticky="ns")

            self._after_id_img = None
            self._after_id_logo = None

            self.root.bind("<Configure>", self._debounced_redimensionar)

            self._ultima_largura_img = 0
            self._ultima_altura_img = 0
            self._ultima_largura_logo = 0
            self._ultima_altura_logo = 0

        except Exception as e:
            tk.Label(self.direita, text="Erro ao carregar imagem:\n" + str(e), bg=self.cor_fundo, fg="#2c2c2c").pack(pady=20)

    def mostrar_tela(self, nome_tela):
        print(f"Tentou mostrar tela: {nome_tela}")

    def _debounced_redimensionar(self, event):
        if self._after_id_img:
            self.after_cancel(self._after_id_img)
        self._after_id_img = self.after(100, self.redimensionar_imagem)

    def redimensionar_imagem(self):
        altura_total = self.root.winfo_height()
        largura_original, altura_original = self.imagem_original.size
        nova_largura = int(largura_original * (altura_total / altura_original))

        if nova_largura == self._ultima_largura_img and altura_total == self._ultima_altura_img:
            return

        self._ultima_largura_img = nova_largura
        self._ultima_altura_img = altura_total

        imagem_redim = self.imagem_original.resize((nova_largura, altura_total), Image.Resampling.LANCZOS)
        self.imagem_tk = ImageTk.PhotoImage(imagem_redim)

        self.label_img.config(image=self.imagem_tk)
        self.label_img.image = self.imagem_tk

        self.grid_columnconfigure(1, minsize=nova_largura)
        self.update_idletasks()

    def redimensionar_logo(self):
        largura_menu = self.esquerda.winfo_width()

        if largura_menu <= 1:
            return  # ainda não carregado

        largura_min = 150
        largura_max = 500

        nova_largura = max(min(largura_menu - 40, largura_max), largura_min)

        largura_original, altura_original = self.logo_img_original.size
        proporcao = altura_original / largura_original
        nova_altura = int(nova_largura * proporcao)

        if nova_largura == self._ultima_largura_logo and nova_altura == self._ultima_altura_logo:
            return

        self._ultima_largura_logo = nova_largura
        self._ultima_altura_logo = nova_altura

        logo_redim = self.logo_img_original.resize((nova_largura, nova_altura), Image.Resampling.LANCZOS)
        self.logo_img_tk = ImageTk.PhotoImage(logo_redim)
        self.label_logo.config(image=self.logo_img_tk)
        self.label_logo.image = self.logo_img_tk

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Foca no Estudo")
    root.geometry("1200x768")
    tela = TelaInicial(root)
    tela.pack(fill="both", expand=True)
    root.mainloop()
