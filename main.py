import tkinter as tk
import os
import random
import pandas as pd
import torch
import feather
import json
import re
import random
import sys

from PIL import Image
from llama_cpp import Llama
from transformers import BlipForQuestionAnswering, AutoProcessor
from telas.tela_inicial import TelaInicial
from telas.tela_perguntas_respostas import TelaPerguntaResposta
from telas.tela_resposta import TelaRespostas
from telas.tela_resultado_final import TelaResultadoFinal
from telas.tela_ranking import TelaRanking

class App(tk.Tk):
    def __init__(self, mode = 'preprocessed'):
        super().__init__()

        self.mode = mode

        self.title("Foca no Estudo")
        self.geometry("1440x768")
        self.resizable(True, True)

        # Variáveis de estado do app
        self.pergunta_atual_idx = 0
        self.tema_atual = "História"
        self.total_acertos = 0
        self.resposta_esperada = {}
        self.perguntas_respostas = []

        self.ranking = [
            (1, "Carlos Filipe", 110)
        ]

        # Dados de apoio
        self.painters = [
            "Leonardo da Vinci",
            "Michelangelo Buonarroti",
            "Sandro Botticelli",
            "Raphael (Raffaello Sanzio)",
            "Francisco Goya",
            "Eugène Delacroix",
            "Gustave Courbet",
            "Édouard Manet",
            "Edvard Munch",
            "Pablo Picasso",
            "Salvador Dalí",
            "Banksy"
        ]

        self.styles = [
            'Expressionismo',
            'Cubismo',
            'Arte Nouveau',
            'Cubismo',
            'Renascimento',
            'Expressionismo',
            'Renascimento',
            'Impressionismo',
            'Primitivismo',
            'Pontilhismo',
            'Pós-Impressionismo',
            'Realismo',
            'Romantismo',
            'Simbolismo',
            'Cubismo'
        ]
        if self.mode == 'preprocessed':
            self.dataset = pd.read_feather('datasets/qa_preprocessed.feather')
        else: 
            self.dataset = pd.read_feather('datasets/squad_pt_tematico.feather')

        self.styles = [item.lower() for item in self.styles]
        self.painters = [item.lower() for item in self.painters]

        # Configuração do modelo BLIP
        model_path = 'filipelemos/blip-artqa-tunned-pt'
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = BlipForQuestionAnswering.from_pretrained(model_path).to(device)
        self.processor = AutoProcessor.from_pretrained(model_path)
        self.device = device

        self.llm = Llama.from_pretrained(
            repo_id="unsloth/Qwen2.5-VL-7B-Instruct-GGUF",
            filename="Qwen2.5-VL-7B-Instruct-Q3_K_M.gguf",
            n_gpu_layers=-1,  # Usa todas as camadas possíveis na GPU
            n_ctx=128000,     # Ajuste conforme o contexto necessário
            n_batch=512,      # Ajuste conforme sua VRAM
            verbose=False
        )

        self.mostrar_tela("TelaInicial")

    def mostrar_tela(self, nome_tela):
        for widget in self.winfo_children():
            widget.destroy()

        if nome_tela == "TelaInicial":
            tela = TelaInicial(self, self)
        elif nome_tela == "TelaRanking":
            tela = TelaRanking(self, ranking=self.ranking, comando_voltar=self.ir_tela_principal)
        elif nome_tela == "TelaResultadoFinal":
            tela = TelaResultadoFinal(self, total_acertos=self.total_acertos, comando_voltar=self.ir_tela_principal, comando_salvar=self.salvar_ranking)
        elif nome_tela == "TelaResposta":
            tela = TelaRespostas(
                self,
                titulo="Resultado da Questão",
                contagem=str(self.pergunta_atual_idx + 1),
                acertou=self.resposta_esperada['acertou'],
                letra_correta=self.resposta_esperada['letra'],
                descricao_correta=self.resposta_esperada['texto'],
                proxima_callback=self.ir_para_proxima,
            )
        elif nome_tela == "TelaPerguntaResposta":
            pergunta = self.perguntas_respostas[self.pergunta_atual_idx]
            tela = TelaPerguntaResposta(
                self,
                imagem_pergunta=pergunta['imagem'],
                texto_pergunta=pergunta["pergunta"],
                alternativas=pergunta["alternativas"],
                titulo=self.tema_atual,
                contagem=str(self.pergunta_atual_idx + 1),
            )
        else:
            tela = tk.Frame(self)
            tk.Label(tela, text="Tela temporária: " + nome_tela, font=("Helvetica", 30)).pack(padx=20, pady=20)

        tela.pack(fill="both", expand=True)

    def gerar_alternativas(self, correta, banco):
        incorretas = [alt for alt in banco if alt != correta]
        alternativas = random.sample(incorretas, 3)
        alternativas.append(correta)
        random.shuffle(alternativas)
        return alternativas

    def perguntar_ia(self, imagem_path, pergunta):
        imagem = Image.open(imagem_path).convert("RGB")
        inputs = self.processor(images=imagem, text=pergunta, return_tensors="pt", truncation=True).to(self.device)
        with torch.no_grad():
            generated_ids = self.model.generate(**inputs, max_length=512)
        resposta = self.processor.tokenizer.decode(generated_ids[0], skip_special_tokens=True)
        return resposta

    def gerar_perguntas(self, tema):
        print(self.mode)
        self.tema_atual = tema
        self.pergunta_atual_idx = 0
        self.total_acertos = 0
        self.perguntas_respostas = []
       
        if tema == 'Arte':

            pasta_imagens = "images"
            extensoes_validas = [".jpg", ".jpeg", ".png", ".bmp"]

            arquivos_imagem = [
                f for f in os.listdir(pasta_imagens)
                if os.path.splitext(f)[1].lower() in extensoes_validas
            ]

            imagens_selecionadas = random.sample(arquivos_imagem, min(10, len(arquivos_imagem)))
            perguntas_possiveis = ["Quem é o pintor da obra?", "Qual é o estilo da obra?"]

            for i, img_nome in enumerate(imagens_selecionadas):
                caminho_img = os.path.join(pasta_imagens, img_nome)
                pergunta = random.choice(perguntas_possiveis)

                resposta_correta = self.perguntar_ia(caminho_img, pergunta)

                if pergunta == "Quem é o pintor da obra?":
                    banco = self.painters
                else:
                    banco = self.styles

                alternativas_texto = self.gerar_alternativas(resposta_correta, banco)

                alternativas = []
                for letra, texto in zip(["A", "B", "C", "D"], alternativas_texto):
                    correta = (texto == resposta_correta)
                    alternativas.append((letra, texto, self.avaliar_resposta, correta))

                pergunta_dict = {
                    "pergunta": pergunta,
                    "alternativas": alternativas,
                    "imagem": caminho_img
                }

                self.perguntas_respostas.append(pergunta_dict)

        elif self.mode == 'preprocessed':
            
            subset = self.dataset.loc[self.dataset['tema'] == tema]
            subset = subset.sample(min(subset.shape[0], 10))

            perguntas_prontas = []
            for _, row in subset.iterrows():
                pergunta = f"CONTEXTO:\n{row['context']}\n\nPERGUNTA:\n{row['pergunta']}"
                alternativas = [
                    ("a", row['resposta'], self.avaliar_resposta, True),
                    ("b", row['alternativa1'], self.avaliar_resposta, False),
                    ("c", row['alternativa2'], self.avaliar_resposta, False),
                    ("d", row['alternativa3'], self.avaliar_resposta, False),
                ]

                random.shuffle(alternativas)
                letras = ['A', 'B', 'C', 'D']
                alternativas_corrigidas = []

                for i, alt in enumerate(alternativas):
                    nova_tupla = (letras[i], alt[1], alt[2], alt[3])
                    alternativas_corrigidas.append(nova_tupla)

                pergunta_dict = {
                    "pergunta": pergunta,
                    "alternativas": alternativas_corrigidas,
                    "imagem": None
                }

                perguntas_prontas.append(pergunta_dict)

            # Carregar dados para serem usados
            self.perguntas_respostas = perguntas_prontas

        elif self.mode == 'gpu':
            print(tema)
            # Filtra os textos da temática seleiconada
            subset = self.dataset.loc[self.dataset['tema'] == tema].sample(10)

            for i in range(len(subset)):
                print(i)
    
                prompt = f'''Considere o texto abaixo:

                {subset.iloc[i]['context']}

                Gere uma pergunta (<pergunta>) e 4 respostas, sendo uma resposta certa obtida no texto (<alternativa_certa>) e três respostas verossímeis que não estão no texto (<errada1>,<errada2>,<errada3>). Todas as respostas precisam ser diferentes entre si e curtas. 

                Retorne a resposta exclusivamente no formato **JSON** com as seguintes chaves:

                {{
                    "pergunta": "<pergunta>",
                    "resposta": "<alternativa_certa>",
                    "alternativa1": "<errada1>", 
                    "alternativa2": "<errada2>",
                    "alternativa3": "<errada3>"
                }}

                Sem explicações, apenas o JSON.'''

                output = self.llm.create_chat_completion(messages=[{"role": "user","content": [{"type": "text","text": prompt}]}], max_tokens=512)

                response = output['choices'][0]['message']['content']

                # Pós-processamento e garantir que só pegue o JSON
                response_clean = response.replace("```json", "").replace("```", "").strip()
                match = re.search(r"(\{.*\})", response_clean, re.DOTALL)
                if match: response_clean = match.group(1)

                # Convertendo para dicionário
                dicionario = json.loads(response_clean)

                pergunta = f"CONTEXTO:\n{subset.iloc[i]['context']}\n\nPERGUNTA:\n{dicionario['pergunta']}"
                alternativas = [
                    ("a", dicionario['resposta'], self.avaliar_resposta, True),
                    ("b", dicionario['alternativa1'], self.avaliar_resposta, False),
                    ("c", dicionario['alternativa2'], self.avaliar_resposta, False),
                    ("d", dicionario['alternativa3'], self.avaliar_resposta, False),
                ]

                # Embaralhar e ajustar letras
                random.shuffle(alternativas)
                letras = ['A', 'B', 'C', 'D']
                alternativas_corrigidas = []

                for i, alt in enumerate(alternativas):
                    nova_tupla = (letras[i], alt[1], alt[2], alt[3])
                    alternativas_corrigidas.append(nova_tupla)

                pergunta_dict = {
                    "pergunta": pergunta,
                    "alternativas": alternativas_corrigidas,
                    "imagem": None
                }

                self.perguntas_respostas.append(pergunta_dict)


        self.mostrar_tela("TelaPerguntaResposta")

    def avaliar_resposta(self, idx, letra, resposta_dada, resposta_esperada):
        print(f"Índice: {idx}")
        print(f"Letra: {letra}")
        print(f"Resposta dada: {resposta_dada}")
        print(f"Resposta esperada: {resposta_esperada}")

        if resposta_dada:
            self.total_acertos += 1

        self.resposta_esperada['acertou'] = resposta_dada
        self.resposta_esperada['letra'] = resposta_esperada[0]
        self.resposta_esperada['texto'] = resposta_esperada[1]

        self.mostrar_tela("TelaResposta")

    def safe_json_loads(x):
        # Se já for dict, retorna direto
        if isinstance(x, dict):
            return x
        # Se for string, tenta limpar e carregar
        if isinstance(x, str):
            x = x.replace('\n', '\\n').replace('\r', '\\r')
            return json.loads(x)
        # Caso inesperado
        raise ValueError(f'Valor inesperado: {type(x)}')

    def ir_para_proxima(self):
        self.pergunta_atual_idx += 1
        if self.pergunta_atual_idx < len(self.perguntas_respostas):
            self.mostrar_tela("TelaPerguntaResposta")
        else:
            self.mostrar_tela("TelaResultadoFinal")

    def ir_tela_principal(self):
        self.mostrar_tela("TelaInicial")

    def salvar_ranking(self, nome):
        if not nome.strip():
            print("Nome vazio. Por favor, digite um nome válido.")
            return

        novo_resultado = (0, nome.strip(), self.total_acertos * 10)
        self.ranking.append(novo_resultado)

        self.ranking.sort(key=lambda x: x[2], reverse=True)
        self.ranking = [(i + 1, nome, pontos) for i, (_, nome, pontos) in enumerate(self.ranking)]

        self.mostrar_tela("TelaRanking")

    def corrigir_funcao(dicionario, funcao_real):
        for alt in dicionario.get('alternativas', []):
            if alt.get('funcao') == 'self.avaliar_resposta':
                alt['funcao'] = funcao_real
        return dicionario


if __name__ == "__main__":

    if len(sys.argv) > 1:
        dispositivo = sys.argv[1].lower()
    else:
        dispositivo = "preprocessed"  # Padrão

    app = App(mode=dispositivo)
    app.mainloop()
