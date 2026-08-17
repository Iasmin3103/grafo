"""
=============================================================================
  DESAFIO 4.0 – Estrutura de Dados Avançadas – UNDB 2024-2
  Aplicação: Mapeamento Urbano com Grafos e Algoritmo de Dijkstra
  Equipe: Victor Bastos Calvet | Iasmin Evelin Oliveira Ribeiro
=============================================================================

  Estrutura utilizada:
  - Lista de Adjacência  : dicionário { vertice: [(vizinho, peso), ...] }
  - Matriz de Adjacência : auxiliar para visualização/consulta O(1)
  - Dijkstra             : heap mínima (heapq) — O((V+E) log V)

=============================================================================
"""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import heapq
import math


# ─────────────────────────────────────────────────────────
#  MODELO DE GRAFO
# ─────────────────────────────────────────────────────────

class GrafoUrbano:
    """
    Grafo dirigido e ponderado representado por lista de adjacência.
    Mantém também uma matriz de adjacência como estrutura auxiliar.
    """

    def __init__(self):
        # Lista de adjacência principal: { nome: [(vizinho, peso), ...] }
        self.lista_adj: dict[str, list[tuple[str, float]]] = {}
        # Posições visuais dos vértices no canvas { nome: (x, y) }
        self.posicoes: dict[str, tuple[float, float]] = {}

    # ── vértices ──────────────────────────────────────────

    def adicionar_vertice(self, nome: str, x: float = 0, y: float = 0) -> bool:
        """Adiciona vértice se não existir. Retorna True em sucesso."""
        if nome in self.lista_adj:
            return False
        self.lista_adj[nome] = []
        self.posicoes[nome] = (x, y)
        return True

    def remover_vertice(self, nome: str) -> bool:
        """Remove vértice e todas as arestas que o envolvem."""
        if nome not in self.lista_adj:
            return False
        del self.lista_adj[nome]
        del self.posicoes[nome]
        # Remove arestas de outros vértices que apontavam para este
        for v in self.lista_adj:
            self.lista_adj[v] = [(viz, p) for viz, p in self.lista_adj[v] if viz != nome]
        return True

    # ── arestas ───────────────────────────────────────────

    def adicionar_aresta(self, origem: str, destino: str, peso: float) -> bool:
        """Adiciona aresta dirigida origem→destino com peso."""
        if origem not in self.lista_adj or destino not in self.lista_adj:
            return False
        # Evita duplicata
        for viz, p in self.lista_adj[origem]:
            if viz == destino:
                return False
        self.lista_adj[origem].append((destino, peso))
        return True

    def remover_aresta(self, origem: str, destino: str) -> bool:
        """Remove aresta origem→destino se existir."""
        if origem not in self.lista_adj:
            return False
        antes = len(self.lista_adj[origem])
        self.lista_adj[origem] = [(v, p) for v, p in self.lista_adj[origem] if v != destino]
        return len(self.lista_adj[origem]) < antes

    # ── matriz de adjacência (auxiliar) ───────────────────

    def matriz_adjacencia(self) -> tuple[list[str], list[list]]:
        """
        Retorna (lista_vertices, matriz) onde matriz[i][j] é o peso
        da aresta i→j ou None se não existir.
        """
        vertices = sorted(self.lista_adj.keys())
        n = len(vertices)
        idx = {v: i for i, v in enumerate(vertices)}
        mat = [[None] * n for _ in range(n)]
        for v in vertices:
            for viz, peso in self.lista_adj[v]:
                mat[idx[v]][idx[viz]] = peso
        return vertices, mat

    # ── Dijkstra ──────────────────────────────────────────

    def dijkstra(self, origem: str) -> tuple[dict[str, float], dict[str, str | None]]:
        """
        Algoritmo de Dijkstra usando heap mínima.
        Retorna:
          dist      – distância mínima da origem até cada vértice
          anterior  – predecessor de cada vértice no caminho mínimo
        Complexidade: O((V + E) log V)
        """
        if origem not in self.lista_adj:
            return {}, {}

        INF = float("inf")
        dist = {v: INF for v in self.lista_adj}
        anterior: dict[str, str | None] = {v: None for v in self.lista_adj}
        dist[origem] = 0

        # Heap: (distância_acumulada, vértice)
        heap: list[tuple[float, str]] = [(0, origem)]

        while heap:
            d_atual, u = heapq.heappop(heap)
            if d_atual > dist[u]:
                continue  # entrada desatualizada
            for vizinho, peso in self.lista_adj[u]:
                nova_dist = dist[u] + peso
                if nova_dist < dist[vizinho]:
                    dist[vizinho] = nova_dist
                    anterior[vizinho] = u
                    heapq.heappush(heap, (nova_dist, vizinho))

        return dist, anterior

    def reconstruir_caminho(self, anterior: dict[str, str | None], destino: str) -> list[str]:
        """Reconstrói o caminho origem→destino a partir do dicionário 'anterior'."""
        caminho = []
        atual: str | None = destino
        while atual is not None:
            caminho.append(atual)
            atual = anterior.get(atual)
        caminho.reverse()
        return caminho

    # ── consultas ─────────────────────────────────────────

    def vertices(self) -> list[str]:
        return list(self.lista_adj.keys())

    def arestas(self) -> list[tuple[str, str, float]]:
        result = []
        for v in self.lista_adj:
            for viz, p in self.lista_adj[v]:
                result.append((v, viz, p))
        return result

    def num_vertices(self) -> int:
        return len(self.lista_adj)

    def num_arestas(self) -> int:
        return sum(len(adj) for adj in self.lista_adj.values())


# ─────────────────────────────────────────────────────────
#  INTERFACE GRÁFICA
# ─────────────────────────────────────────────────────────

COR_FUNDO       = "#0F1B2D"
COR_CANVAS      = "#1A2B45"
COR_PANEL       = "#162035"
COR_VERTICE     = "#2196F3"
COR_VERTICE_SEL = "#F7941D"
COR_VERTICE_SRC = "#2ECC71"
COR_ARESTA      = "#4A90D9"
COR_ARESTA_MIN  = "#F7941D"
COR_TEXTO_CLARA = "#FFFFFF"
COR_TEXTO_MID   = "#A0C4E8"
COR_BTN         = "#1C6EA4"
COR_BTN_HOVER   = "#2196F3"
COR_BTN_DANGER  = "#C0392B"
COR_ACENTO      = "#F7941D"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Mapeamento Urbano — Grafos + Dijkstra  |  UNDB 2024-2")
        self.geometry("1280x740")
        self.configure(bg=COR_FUNDO)
        self.resizable(True, True)

        self.grafo = GrafoUrbano()
        self._carregar_exemplo()

        # estado de interação
        self._vertice_selecionado: str | None = None
        self._origem_aresta: str | None = None
        self._arrastando: str | None = None
        self._drag_dx = self._drag_dy = 0
        self._caminho_atual: list[str] = []
        self._distancias_atuais: dict[str, float] = {}

        self._construir_ui()
        self._redesenhar()

    # ── dados de exemplo ──────────────────────────────────

    def _carregar_exemplo(self):
        """Grafo de exemplo com bairros de uma cidade fictícia."""
        vertices = [
            ("Centro",     400, 200),
            ("Norte",      400,  60),
            ("Sul",        400, 360),
            ("Leste",      600, 200),
            ("Oeste",      200, 200),
            ("Nordeste",   600,  60),
            ("Sudeste",    600, 360),
            ("Sudoeste",   200, 360),
        ]
        for nome, x, y in vertices:
            self.grafo.adicionar_vertice(nome, x, y)

        arestas = [
            ("Centro",   "Norte",    8),
            ("Centro",   "Sul",      6),
            ("Centro",   "Leste",    5),
            ("Centro",   "Oeste",    7),
            ("Norte",    "Nordeste", 4),
            ("Norte",    "Centro",   8),
            ("Leste",    "Nordeste", 6),
            ("Leste",    "Sudeste",  5),
            ("Sul",      "Sudeste",  7),
            ("Sul",      "Sudoeste", 4),
            ("Oeste",    "Sudoeste", 6),
            ("Nordeste", "Leste",    6),
            ("Sudeste",  "Sul",      7),
            ("Sudoeste", "Oeste",    6),
            ("Sudoeste", "Sul",      4),
        ]
        for o, d, p in arestas:
            self.grafo.adicionar_aresta(o, d, p)

    # ── layout ────────────────────────────────────────────

    def _construir_ui(self):
        # Frame principal
        main = tk.Frame(self, bg=COR_FUNDO)
        main.pack(fill="both", expand=True, padx=10, pady=8)

        # Painel esquerdo (controles)
        painel = tk.Frame(main, bg=COR_PANEL, width=260)
        painel.pack(side="left", fill="y", padx=(0, 10))
        painel.pack_propagate(False)
        self._construir_painel(painel)

        # Área direita (canvas + status)
        direita = tk.Frame(main, bg=COR_FUNDO)
        direita.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(direita, bg=COR_CANVAS, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Button-1>",        self._click_canvas)
        self.canvas.bind("<B1-Motion>",       self._drag_canvas)
        self.canvas.bind("<ButtonRelease-1>", self._soltar_drag)
        self.canvas.bind("<Button-3>",        self._click_direito)

        # Barra de status
        self.status_var = tk.StringVar(value="✓ Grafo de exemplo carregado. Clique em um vértice para selecionar.")
        status_bar = tk.Label(direita, textvariable=self.status_var,
                              bg="#0D1525", fg=COR_TEXTO_MID,
                              font=("Consolas", 9), anchor="w", pady=4, padx=8)
        status_bar.pack(fill="x")

    def _construir_painel(self, parent):
        # Cabeçalho
        tk.Label(parent, text="Mapeamento Urbano", bg=COR_PANEL,
                 fg=COR_ACENTO, font=("Calibri", 14, "bold"),
                 pady=12).pack(fill="x")
        tk.Label(parent, text="Grafos + Dijkstra", bg=COR_PANEL,
                 fg=COR_TEXTO_MID, font=("Calibri", 10)).pack()
        tk.Label(parent, text="UNDB – Desafio 4.0  |  2024-2", bg=COR_PANEL,
                 fg="#4A6A8A", font=("Calibri", 8)).pack(pady=(0, 10))

        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=4)

        # Seção: Vértices
        tk.Label(parent, text="VÉRTICES", bg=COR_PANEL, fg=COR_ACENTO,
                 font=("Calibri", 9, "bold")).pack(anchor="w", padx=14, pady=(8, 2))
        self._btn(parent, "＋ Adicionar Vértice",   self._acao_add_vertice)
        self._btn(parent, "✕ Remover Vértice",      self._acao_rem_vertice, danger=True)

        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=8)

        # Seção: Arestas
        tk.Label(parent, text="ARESTAS", bg=COR_PANEL, fg=COR_ACENTO,
                 font=("Calibri", 9, "bold")).pack(anchor="w", padx=14, pady=(0, 2))
        tk.Label(parent, text="Selecione origem e destino no canvas\n(clique → clique) e use o botão abaixo.",
                 bg=COR_PANEL, fg=COR_TEXTO_MID, font=("Calibri", 8),
                 justify="left", wraplength=230).pack(anchor="w", padx=14)
        self._btn(parent, "➔ Conectar Selecionados",  self._acao_conectar)
        self._btn(parent, "✕ Remover Aresta",         self._acao_rem_aresta, danger=True)

        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=8)

        # Seção: Dijkstra
        tk.Label(parent, text="DIJKSTRA", bg=COR_PANEL, fg=COR_ACENTO,
                 font=("Calibri", 9, "bold")).pack(anchor="w", padx=14, pady=(0, 2))

        tk.Label(parent, text="Origem:", bg=COR_PANEL, fg=COR_TEXTO_CLARA,
                 font=("Calibri", 9)).pack(anchor="w", padx=14)
        self.combo_origem = ttk.Combobox(parent, state="readonly", width=24)
        self.combo_origem.pack(padx=14, pady=2)

        tk.Label(parent, text="Destino (opcional):", bg=COR_PANEL, fg=COR_TEXTO_CLARA,
                 font=("Calibri", 9)).pack(anchor="w", padx=14, pady=(4, 0))
        self.combo_destino = ttk.Combobox(parent, state="readonly", width=24)
        self.combo_destino.pack(padx=14, pady=2)

        self._btn(parent, "▶  Executar Dijkstra",    self._acao_dijkstra)
        self._btn(parent, "↺  Limpar Resultado",     self._acao_limpar_dijkstra)

        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=8)

        # Resultado
        tk.Label(parent, text="RESULTADO", bg=COR_PANEL, fg=COR_ACENTO,
                 font=("Calibri", 9, "bold")).pack(anchor="w", padx=14)
        self.txt_resultado = tk.Text(parent, height=8, bg="#0D1525",
                                     fg=COR_TEXTO_CLARA, font=("Consolas", 8),
                                     relief="flat", bd=0, padx=6, pady=4,
                                     wrap="word", state="disabled")
        self.txt_resultado.pack(fill="x", padx=10, pady=(4, 0))

        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=8)

        # Estatísticas
        self.lbl_stats = tk.Label(parent, text="", bg=COR_PANEL,
                                   fg=COR_TEXTO_MID, font=("Calibri", 8),
                                   justify="left")
        self.lbl_stats.pack(anchor="w", padx=14)

        # Matriz de adjacência
        self._btn(parent, "🔲 Ver Matriz Adj.",      self._acao_matriz)

        # Legenda
        self._construir_legenda(parent)

    def _construir_legenda(self, parent):
        ttk.Separator(parent, orient="horizontal").pack(fill="x", padx=10, pady=8)
        tk.Label(parent, text="LEGENDA", bg=COR_PANEL, fg=COR_ACENTO,
                 font=("Calibri", 9, "bold")).pack(anchor="w", padx=14)
        legenda = [
            (COR_VERTICE_SRC, "Vértice origem (Dijkstra)"),
            (COR_VERTICE_SEL, "Vértice selecionado / caminho"),
            (COR_VERTICE,     "Vértice normal"),
            (COR_ARESTA_MIN,  "Caminho mínimo"),
            (COR_ARESTA,      "Aresta normal"),
        ]
        for cor, texto in legenda:
            f = tk.Frame(parent, bg=COR_PANEL)
            f.pack(anchor="w", padx=14, pady=1)
            tk.Canvas(f, width=14, height=14, bg=COR_PANEL,
                      highlightthickness=0).pack(side="left")
            c = tk.Canvas(f, width=14, height=14, bg=COR_PANEL, highlightthickness=0)
            c.pack(side="left")
            c.create_oval(2, 2, 12, 12, fill=cor, outline="")
            tk.Label(f, text=texto, bg=COR_PANEL, fg=COR_TEXTO_MID,
                     font=("Calibri", 8)).pack(side="left")

        tk.Label(parent, text="\nClique direito → menu de contexto",
                 bg=COR_PANEL, fg="#4A6A8A", font=("Calibri", 7),
                 justify="left", wraplength=230).pack(anchor="w", padx=14)

    def _btn(self, parent, texto, cmd, danger=False):
        cor = COR_BTN_DANGER if danger else COR_BTN
        b = tk.Button(parent, text=texto, command=cmd, bg=cor,
                      fg="white", relief="flat", font=("Calibri", 9),
                      pady=5, cursor="hand2", activebackground=COR_BTN_HOVER,
                      activeforeground="white")
        b.pack(fill="x", padx=14, pady=2)
        return b

    # ── desenho ───────────────────────────────────────────

    def _redesenhar(self):
        self.canvas.delete("all")
        caminho_set = set(zip(self._caminho_atual, self._caminho_atual[1:])) if len(self._caminho_atual) > 1 else set()

        # Arestas
        for origem, destino, peso in self.grafo.arestas():
            x1, y1 = self.grafo.posicoes[origem]
            x2, y2 = self.grafo.posicoes[destino]
            no_caminho = (origem, destino) in caminho_set
            cor = COR_ARESTA_MIN if no_caminho else COR_ARESTA
            largura = 3 if no_caminho else 1.5

            # Linha
            self.canvas.create_line(x1, y1, x2, y2, fill=cor, width=largura,
                                    arrow=tk.LAST, arrowshape=(12, 16, 5),
                                    tags="aresta")
            # Peso
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_text(mx + 8, my - 8, text=str(int(peso)),
                                    fill=cor, font=("Consolas", 8, "bold"),
                                    tags="peso")

        # Vértices
        R = 22
        for nome in self.grafo.vertices():
            x, y = self.grafo.posicoes[nome]
            # Cor do vértice
            if self._caminho_atual and nome == self._caminho_atual[0]:
                cor_v = COR_VERTICE_SRC
            elif nome in self._caminho_atual:
                cor_v = COR_VERTICE_SEL
            elif nome == self._vertice_selecionado or nome == self._origem_aresta:
                cor_v = COR_VERTICE_SEL
            else:
                cor_v = COR_VERTICE

            # Sombra
            self.canvas.create_oval(x-R+2, y-R+2, x+R+2, y+R+2,
                                    fill="#0A1520", outline="", tags=f"v_{nome}")
            # Círculo
            self.canvas.create_oval(x-R, y-R, x+R, y+R,
                                    fill=cor_v, outline="white", width=2,
                                    tags=f"v_{nome}")
            # Label nome
            self.canvas.create_text(x, y, text=nome,
                                    fill="white", font=("Calibri", 9, "bold"),
                                    tags=f"v_{nome}")
            # Distância Dijkstra (se disponível)
            if nome in self._distancias_atuais:
                d = self._distancias_atuais[nome]
                txt = f"{int(d)}km" if d != float("inf") else "∞"
                self.canvas.create_text(x, y + R + 10, text=txt,
                                        fill=COR_ACENTO if d != float("inf") else "#666",
                                        font=("Consolas", 8))

        # Indicador de origem de aresta
        if self._origem_aresta and self._origem_aresta in self.grafo.posicoes:
            ox, oy = self.grafo.posicoes[self._origem_aresta]
            self.canvas.create_text(ox, oy - R - 12,
                                    text="ORIGEM", fill=COR_ACENTO,
                                    font=("Calibri", 7, "bold"))

        self._atualizar_combos()
        self._atualizar_stats()

    def _atualizar_combos(self):
        vertices = sorted(self.grafo.vertices())
        self.combo_origem["values"]  = vertices
        self.combo_destino["values"] = ["(todos)"] + vertices
        if not self.combo_destino.get():
            self.combo_destino.set("(todos)")

    def _atualizar_stats(self):
        v = self.grafo.num_vertices()
        e = self.grafo.num_arestas()
        self.lbl_stats.config(text=f"Vértices: {v}   |   Arestas: {e}")

    # ── eventos do canvas ─────────────────────────────────

    def _vertice_em(self, x, y, raio=26) -> str | None:
        for nome in self.grafo.vertices():
            vx, vy = self.grafo.posicoes[nome]
            if math.hypot(x - vx, y - vy) <= raio:
                return nome
        return None

    def _click_canvas(self, event):
        nome = self._vertice_em(event.x, event.y)
        if nome:
            if self._origem_aresta and self._origem_aresta != nome:
                # segundo clique → define destino (mas não conecta ainda)
                self._vertice_selecionado = nome
                self.status_var.set(f"Destino '{nome}' selecionado. Use 'Conectar Selecionados' para criar aresta.")
            else:
                self._vertice_selecionado = nome
                self.status_var.set(f"'{nome}' selecionado. Clique direito para mais opções.")
            self._arrastando = nome
            vx, vy = self.grafo.posicoes[nome]
            self._drag_dx = vx - event.x
            self._drag_dy = vy - event.y
        else:
            self._vertice_selecionado = None
            self._origem_aresta = None
            self.status_var.set("Clique num vértice para selecioná-lo.")
        self._redesenhar()

    def _drag_canvas(self, event):
        if self._arrastando:
            nx = event.x + self._drag_dx
            ny = event.y + self._drag_dy
            self.grafo.posicoes[self._arrastando] = (nx, ny)
            self._redesenhar()

    def _soltar_drag(self, _event):
        self._arrastando = None

    def _click_direito(self, event):
        nome = self._vertice_em(event.x, event.y)
        menu = tk.Menu(self, tearoff=0, bg="#1A2B45", fg="white",
                       activebackground=COR_BTN, activeforeground="white")
        if nome:
            menu.add_command(label=f"  ▶ Dijkstra a partir de '{nome}'",
                             command=lambda: self._dijkstra_de(nome))
            menu.add_separator()
            menu.add_command(label=f"  ➔ Definir como origem de aresta",
                             command=lambda: self._definir_origem_aresta(nome))
            menu.add_separator()
            menu.add_command(label=f"  ✕ Remover '{nome}'",
                             command=lambda: self._remover_vertice_direto(nome))
        else:
            menu.add_command(label="  ＋ Adicionar vértice aqui",
                             command=lambda: self._add_vertice_em(event.x, event.y))
        menu.tk_popup(event.x_root, event.y_root)

    # ── ações dos botões ──────────────────────────────────

    def _acao_add_vertice(self):
        nome = simpledialog.askstring("Novo Vértice", "Nome do bairro/ponto:", parent=self)
        if nome:
            nome = nome.strip()
            if not nome:
                return
            cx = self.canvas.winfo_width()  // 2
            cy = self.canvas.winfo_height() // 2
            if not self.grafo.adicionar_vertice(nome, cx + 60, cy):
                messagebox.showerror("Erro", f"O vértice '{nome}' já existe.")
            else:
                self.status_var.set(f"Vértice '{nome}' adicionado.")
            self._redesenhar()

    def _add_vertice_em(self, x, y):
        nome = simpledialog.askstring("Novo Vértice", "Nome do bairro/ponto:", parent=self)
        if nome:
            nome = nome.strip()
            if not self.grafo.adicionar_vertice(nome, x, y):
                messagebox.showerror("Erro", f"O vértice '{nome}' já existe.")
            else:
                self.status_var.set(f"Vértice '{nome}' adicionado.")
            self._redesenhar()

    def _acao_rem_vertice(self):
        nome = simpledialog.askstring("Remover Vértice", "Nome do vértice:", parent=self)
        if nome:
            self._remover_vertice_direto(nome.strip())

    def _remover_vertice_direto(self, nome):
        if not self.grafo.remover_vertice(nome):
            messagebox.showerror("Erro", f"Vértice '{nome}' não encontrado.")
        else:
            if self._vertice_selecionado == nome:
                self._vertice_selecionado = None
            if self._origem_aresta == nome:
                self._origem_aresta = None
            self._caminho_atual = []
            self._distancias_atuais = {}
            self.status_var.set(f"Vértice '{nome}' removido.")
        self._redesenhar()

    def _definir_origem_aresta(self, nome):
        self._origem_aresta = nome
        self._vertice_selecionado = nome
        self.status_var.set(f"'{nome}' definido como origem. Clique em outro vértice para selecionar destino.")
        self._redesenhar()

    def _acao_conectar(self):
        if not self._origem_aresta or not self._vertice_selecionado:
            messagebox.showinfo("Atenção",
                                "Defina a origem (clique direito → 'Definir como origem') "
                                "e selecione o destino clicando nele.")
            return
        if self._origem_aresta == self._vertice_selecionado:
            messagebox.showwarning("Aviso", "Origem e destino não podem ser iguais.")
            return
        peso_str = simpledialog.askstring(
            "Peso da Aresta",
            f"Distância (km) de '{self._origem_aresta}' → '{self._vertice_selecionado}':",
            parent=self)
        if peso_str is None:
            return
        try:
            peso = float(peso_str)
            if peso <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Digite um número positivo.")
            return
        if not self.grafo.adicionar_aresta(self._origem_aresta, self._vertice_selecionado, peso):
            messagebox.showerror("Erro", "Aresta já existe ou vértice inválido.")
        else:
            self.status_var.set(f"Aresta {self._origem_aresta} → {self._vertice_selecionado} ({peso}km) criada.")
            self._origem_aresta = None
            self._vertice_selecionado = None
        self._redesenhar()

    def _acao_rem_aresta(self):
        origem = simpledialog.askstring("Remover Aresta", "Vértice ORIGEM:", parent=self)
        if not origem:
            return
        destino = simpledialog.askstring("Remover Aresta", "Vértice DESTINO:", parent=self)
        if not destino:
            return
        if not self.grafo.remover_aresta(origem.strip(), destino.strip()):
            messagebox.showerror("Erro", "Aresta não encontrada.")
        else:
            self.status_var.set(f"Aresta {origem} → {destino} removida.")
        self._redesenhar()

    def _acao_dijkstra(self):
        origem = self.combo_origem.get()
        if not origem:
            messagebox.showinfo("Atenção", "Selecione a origem.")
            return
        self._dijkstra_de(origem)

    def _dijkstra_de(self, origem: str):
        dist, anterior = self.grafo.dijkstra(origem)
        self._distancias_atuais = dist

        destino = self.combo_destino.get()
        if destino and destino != "(todos)" and destino in dist:
            caminho = self.grafo.reconstruir_caminho(anterior, destino)
            self._caminho_atual = caminho
            d = dist[destino]
            linhas = [f"Menor caminho: {origem} → {destino}",
                      f"Distância total: {int(d)} km" if d != float("inf") else "Sem caminho!",
                      f"Rota: {' → '.join(caminho)}"]
        else:
            self._caminho_atual = [origem]
            linhas = [f"Dijkstra a partir de '{origem}':", ""]
            for v in sorted(dist):
                d = dist[v]
                caminho = self.grafo.reconstruir_caminho(anterior, v)
                if d == float("inf"):
                    linhas.append(f"  {v}: inalcançável")
                else:
                    rota = " → ".join(caminho)
                    linhas.append(f"  {v}: {int(d)}km  [{rota}]")

        self._exibir_resultado("\n".join(linhas))
        self.status_var.set(f"✓ Dijkstra executado a partir de '{origem}'.")
        self._redesenhar()

    def _acao_limpar_dijkstra(self):
        self._caminho_atual = []
        self._distancias_atuais = {}
        self._exibir_resultado("")
        self.status_var.set("Resultado limpo.")
        self._redesenhar()

    def _exibir_resultado(self, texto: str):
        self.txt_resultado.config(state="normal")
        self.txt_resultado.delete("1.0", tk.END)
        self.txt_resultado.insert("1.0", texto)
        self.txt_resultado.config(state="disabled")

    def _acao_matriz(self):
        vertices, mat = self.grafo.matriz_adjacencia()
        if not vertices:
            messagebox.showinfo("Matriz", "Grafo vazio.")
            return

        win = tk.Toplevel(self)
        win.title("Matriz de Adjacência")
        win.configure(bg=COR_FUNDO)
        win.geometry("700x420")

        tk.Label(win, text="Matriz de Adjacência",
                 bg=COR_FUNDO, fg=COR_ACENTO,
                 font=("Calibri", 13, "bold")).pack(pady=8)
        tk.Label(win, text="Células mostram o peso da aresta (linha→coluna). '—' indica sem aresta.",
                 bg=COR_FUNDO, fg=COR_TEXTO_MID, font=("Calibri", 9)).pack()

        frame = tk.Frame(win, bg=COR_FUNDO)
        frame.pack(expand=True, fill="both", padx=16, pady=8)

        n = len(vertices)
        col_w = max(70, 560 // (n + 1))

        # Cabeçalho
        tk.Label(frame, text="", bg="#0D1525", fg="white",
                 font=("Consolas", 9), width=10, relief="flat",
                 bd=1).grid(row=0, column=0, sticky="nsew", padx=1, pady=1)
        for j, v in enumerate(vertices):
            tk.Label(frame, text=v, bg=BLUE, fg="white",
                     font=("Consolas", 8, "bold"), width=10, relief="flat",
                     bd=1).grid(row=0, column=j+1, sticky="nsew", padx=1, pady=1)

        for i, u in enumerate(vertices):
            tk.Label(frame, text=u, bg=BLUE, fg="white",
                     font=("Consolas", 8, "bold"), width=10, relief="flat",
                     bd=1).grid(row=i+1, column=0, sticky="nsew", padx=1, pady=1)
            for j in range(n):
                val = mat[i][j]
                txt = str(int(val)) if val is not None else "—"
                bg = "#1A3A5C" if val is not None else "#0D1525"
                fg = COR_ACENTO if val is not None else "#334"
                tk.Label(frame, text=txt, bg=bg, fg=fg,
                         font=("Consolas", 9), width=10, relief="flat",
                         bd=1).grid(row=i+1, column=j+1, sticky="nsew", padx=1, pady=1)


# ─────────────────────────────────────────────────────────
#  PONTO DE ENTRADA
# ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
