import os
import django
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# Inicializa o ambiente Django antes de importar os models
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "medcontrol_backend.settings")
django.setup()

from estoque.models import Medicamento, Lote


class MedControlApp:
    # Paleta inspirada em sistemas PDV / ERP de farmácia e supermercado
    COR_PRIMARIA = "#0F4C81"      # Azul corporativo forte (Cabeçalho)
    COR_SECUNDARIA = "#1B6CA8"    # Azul destaque (Abas ativas / Botões)
    COR_SUCESSO = "#1E8449"       # Verde operação (Dar Baixa / Salvar)
    COR_ALERTA = "#D68910"        # Laranja/Âmbar (Vence em breve)
    COR_PERIGO = "#C0392B"        # Vermelho crítico (Vencido)
    COR_FUNDO = "#F4F6F9"         # Cinza gelo suave (Fundo geral)
    COR_CARD = "#FFFFFF"          # Branco puro (Painéis e Cards)
    COR_TEXTO = "#1F2937"         # Cinza escuro legível
    COR_BORDA = "#D1D5DB"         # Borda sutil

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("MedControl ERP • Gestão de Estoque e Validade (FEFO)")
        self.root.geometry("980x660")
        self.root.minsize(900, 600)
        self.root.configure(bg=self.COR_FUNDO)

        self._configurar_estilos()
        self._montar_cabecalho()
        self._montar_kpis()
        self._montar_corpo_principal()
        self._montar_rodape()
        self.atualizar_tudo()

    # ---------------- ESTILIZAÇÃO MODERNA (TTK) ----------------
    def _configurar_estilos(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")

        # Configurações gerais
        style.configure(".", font=("Segoe UI", 10), background=self.COR_FUNDO, foreground=self.COR_TEXTO)
        style.configure("Card.TFrame", background=self.COR_CARD, relief="flat")
        style.configure("Card.TLabelframe", background=self.COR_CARD, bordercolor=self.COR_BORDA, relief="solid")
        style.configure(
            "Card.TLabelframe.Label",
            background=self.COR_CARD,
            foreground=self.COR_PRIMARIA,
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("Card.TLabel", background=self.COR_CARD, foreground=self.COR_TEXTO, font=("Segoe UI", 10))

        # Abas (Notebook) estilo PDV
        style.configure("TNotebook", background=self.COR_FUNDO, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI", 10, "bold"),
            padding=[18, 9],
            background="#E5E7EB",
            foreground="#374151",
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.COR_CARD), ("active", "#D1D5DB")],
            foreground=[("selected", self.COR_PRIMARIA)],
        )

        # Inputs e Combobox
        style.configure("TEntry", padding=6, fieldbackground="#FFFFFF", bordercolor=self.COR_BORDA)
        style.configure("TCombobox", padding=6, fieldbackground="#FFFFFF", bordercolor=self.COR_BORDA)

        # Botões de Ação
        style.configure(
            "Success.TButton",
            font=("Segoe UI", 10, "bold"),
            background=self.COR_SUCESSO,
            foreground="white",
            padding=[14, 7],
            borderwidth=0,
        )
        style.map("Success.TButton", background=[("active", "#145A32")])

        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 10, "bold"),
            background=self.COR_SECUNDARIA,
            foreground="white",
            padding=[14, 7],
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", self.COR_PRIMARIA)])

        # Tabela (Treeview) estilo Grade de Estoque
        style.configure(
            "Treeview",
            background="#FFFFFF",
            foreground=self.COR_TEXTO,
            rowheight=30,
            fieldbackground="#FFFFFF",
            font=("Segoe UI", 10),
            bordercolor=self.COR_BORDA,
        )
        style.configure(
            "Treeview.Heading",
            background=self.COR_PRIMARIA,
            foreground="white",
            font=("Segoe UI", 10, "bold"),
            padding=[8, 8],
            relief="flat",
        )
        style.map("Treeview.Heading", background=[("active", self.COR_SECUNDARIA)])
        style.map("Treeview", background=[("selected", "#D6EAF8")], foreground=[("selected", "#0F4C81")])

    # ---------------- TOPO: BARRA DE SISTEMA ----------------
    def _montar_cabecalho(self):
        header = tk.Frame(self.root, bg=self.COR_PRIMARIA, height=62)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="✚  MEDCONTROL ERP",
            bg=self.COR_PRIMARIA,
            fg="white",
            font=("Segoe UI", 15, "bold"),
        ).pack(side="left", padx=20)

        tk.Label(
            header,
            text="Frente de Controle Farmacêutico • Algoritmo FEFO",
            bg=self.COR_PRIMARIA,
            fg="#BFDBFE",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=5)

        self.lbl_data_topo = tk.Label(
            header,
            text=datetime.now().strftime("Operação: %d/%m/%Y"),
            bg=self.COR_PRIMARIA,
            fg="white",
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_data_topo.pack(side="right", padx=20)

    # ---------------- PAINEL DE INDICADORES (KPIs) ----------------
    def _montar_kpis(self):
        kpi_container = tk.Frame(self.root, bg=self.COR_FUNDO)
        kpi_container.pack(fill="x", padx=20, pady=(14, 6))

        self.var_kpi_produtos = tk.StringVar(value="0")
        self.var_kpi_unidades = tk.StringVar(value="0")
        self.var_kpi_atencao = tk.StringVar(value="0")
        self.var_kpi_vencidos = tk.StringVar(value="0")

        cards = [
            ("PRODUTOS CADASTRADOS", self.var_kpi_produtos, self.COR_PRIMARIA),
            ("UNIDADES EM ESTOQUE", self.var_kpi_unidades, self.COR_SUCESSO),
            ("VENCENDO EM 30 DIAS", self.var_kpi_atencao, self.COR_ALERTA),
            ("LOTES VENCIDOS", self.var_kpi_vencidos, self.COR_PERIGO),
        ]

        for idx, (titulo, var, cor_borda) in enumerate(cards):
            card = tk.Frame(
                kpi_container,
                bg=self.COR_CARD,
                highlightbackground=self.COR_BORDA,
                highlightthickness=1,
            )
            card.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 8, 0))
            kpi_container.columnconfigure(idx, weight=1)

            # Faixa colorida superior no card
            tk.Frame(card, bg=cor_borda, height=4).pack(fill="x")

            tk.Label(
                card,
                text=titulo,
                bg=self.COR_CARD,
                fg="#6B7280",
                font=("Segoe UI", 8, "bold"),
            ).pack(anchor="w", padx=12, pady=(8, 2))

            tk.Label(
                card,
                textvariable=var,
                bg=self.COR_CARD,
                fg=cor_borda,
                font=("Segoe UI", 18, "bold"),
            ).pack(anchor="w", padx=12, pady=(0, 10))

    # ---------------- CORPO PRINCIPAL (ABAS) ----------------
    def _montar_corpo_principal(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.aba_estoque = ttk.Frame(self.notebook, style="Card.TFrame")
        self.aba_cadastro = ttk.Frame(self.notebook, style="Card.TFrame")
        self.aba_alertas = ttk.Frame(self.notebook, style="Card.TFrame")

        self.notebook.add(self.aba_estoque, text="  📦 Estoque & Baixa FEFO  ")
        self.notebook.add(self.aba_cadastro, text="  ➕ Cadastrar Produto / Lote  ")
        self.notebook.add(self.aba_alertas, text="  ⚠️ Alertas de Validade  ")

        self._montar_aba_estoque()
        self._montar_aba_cadastro()
        self._montar_aba_alertas()

    # ---------------- ABA 1: ESTOQUE E BAIXA FEFO ----------------
    def _montar_aba_estoque(self):
        # Barra de operação estilo PDV
        frame_topo = ttk.LabelFrame(
            self.aba_estoque,
            text="  SAÍDA AUTOMÁTICA DE MERCADORIA (PRIORIDADE FEFO)  ",
            style="Card.TLabelframe",
        )
        frame_topo.pack(fill="x", padx=16, pady=14)

        ttk.Label(frame_topo, text="Medicamento:", style="Card.TLabel").grid(row=0, column=0, padx=(12, 5), pady=12)
        self.combo_saida_med = ttk.Combobox(frame_topo, state="readonly", width=34)
        self.combo_saida_med.grid(row=0, column=1, padx=5, pady=12)

        ttk.Label(frame_topo, text="Quantidade:", style="Card.TLabel").grid(row=0, column=2, padx=(15, 5), pady=12)
        self.entry_qtd_saida = ttk.Entry(frame_topo, width=12, font=("Segoe UI", 10, "bold"))
        self.entry_qtd_saida.grid(row=0, column=3, padx=5, pady=12)

        btn_baixar = ttk.Button(
            frame_topo,
            text="✔ Confirmar Baixa FEFO",
            style="Success.TButton",
            command=self.executar_baixa_fefo,
        )
        btn_baixar.grid(row=0, column=4, padx=16, pady=12)

        # Tabela com Scrollbar
        frame_tabela = tk.Frame(self.aba_estoque, bg=self.COR_CARD)
        frame_tabela.pack(fill="both", expand=True, padx=16, pady=(0, 14))

        scrollbar = ttk.Scrollbar(frame_tabela, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        colunas = ("id", "medicamento", "principio", "lote", "quantidade", "validade", "status")
        self.tree_lotes = ttk.Treeview(
            frame_tabela,
            columns=colunas,
            show="headings",
            yscrollcommand=scrollbar.set,
        )
        scrollbar.config(command=self.tree_lotes.yview)

        config_colunas = [
            ("id", "Cód.", 55),
            ("medicamento", "Medicamento", 210),
            ("principio", "Princípio Ativo", 180),
            ("lote", "Lote", 110),
            ("quantidade", "Saldo (Un.)", 95),
            ("validade", "Vencimento", 110),
            ("status", "Status", 140),
        ]
        for col, texto, largura in config_colunas:
            self.tree_lotes.heading(col, text=texto)
            alinhamento = "w" if col in ("medicamento", "principio") else "center"
            self.tree_lotes.column(col, width=largura, anchor=alinhamento)

        # Cores condicionais nas linhas da tabela
        self.tree_lotes.tag_configure("par", background="#FFFFFF")
        self.tree_lotes.tag_configure("impar", background="#F8FAFC")
        self.tree_lotes.tag_configure("alerta", background="#FEF9E7", foreground="#9A7D0A")
        self.tree_lotes.tag_configure("vencido", background="#FDEDEC", foreground="#922B21")

        self.tree_lotes.pack(fill="both", expand=True)

    # ---------------- ABA 2: CADASTROS ----------------
    def _montar_aba_cadastro(self):
        # Card 1: Novo Medicamento
        frame_med = ttk.LabelFrame(
            self.aba_cadastro,
            text="  1. CADASTRO DE NOVO PRODUTO / MEDICAMENTO  ",
            style="Card.TLabelframe",
        )
        frame_med.pack(fill="x", padx=16, pady=(16, 10))

        ttk.Label(frame_med, text="Nome Comercial:", style="Card.TLabel").grid(row=0, column=0, padx=(12, 5), pady=14)
        self.entry_med_nome = ttk.Entry(frame_med, width=28)
        self.entry_med_nome.grid(row=0, column=1, padx=5, pady=14)

        ttk.Label(frame_med, text="Princípio Ativo:", style="Card.TLabel").grid(row=0, column=2, padx=(15, 5), pady=14)
        self.entry_med_principio = ttk.Entry(frame_med, width=28)
        self.entry_med_principio.grid(row=0, column=3, padx=5, pady=14)

        ttk.Button(
            frame_med,
            text="Salvar Produto",
            style="Primary.TButton",
            command=self.salvar_medicamento,
        ).grid(row=0, column=4, padx=16, pady=14)

        # Card 2: Novo Lote
        frame_lote = ttk.LabelFrame(
            self.aba_cadastro,
            text="  2. ENTRADA DE LOTE NO ESTOQUE  ",
            style="Card.TLabelframe",
        )
        frame_lote.pack(fill="x", padx=16, pady=10)

        ttk.Label(frame_lote, text="Medicamento:", style="Card.TLabel").grid(row=0, column=0, padx=(12, 5), pady=10, sticky="e")
        self.combo_lote_med = ttk.Combobox(frame_lote, state="readonly", width=26)
        self.combo_lote_med.grid(row=0, column=1, padx=5, pady=10, sticky="w")

        ttk.Label(frame_lote, text="Código do Lote:", style="Card.TLabel").grid(row=0, column=2, padx=(15, 5), pady=10, sticky="e")
        self.entry_codigo_lote = ttk.Entry(frame_lote, width=22)
        self.entry_codigo_lote.grid(row=0, column=3, padx=5, pady=10, sticky="w")

        ttk.Label(frame_lote, text="Quantidade:", style="Card.TLabel").grid(row=1, column=0, padx=(12, 5), pady=12, sticky="e")
        self.entry_qtd_lote = ttk.Entry(frame_lote, width=15)
        self.entry_qtd_lote.grid(row=1, column=1, padx=5, pady=12, sticky="w")

        ttk.Label(frame_lote, text="Validade (AAAA-MM-DD):", style="Card.TLabel").grid(row=1, column=2, padx=(15, 5), pady=12, sticky="e")
        self.entry_validade = ttk.Entry(frame_lote, width=22)
        self.entry_validade.grid(row=1, column=3, padx=5, pady=12, sticky="w")

        ttk.Button(
            frame_lote,
            text="Registrar Lote",
            style="Success.TButton",
            command=self.salvar_lote,
        ).grid(row=1, column=4, padx=16, pady=12)

    # ---------------- ABA 3: ALERTAS DE VENCIMENTO ----------------
    def _montar_aba_alertas(self):
        frame_filtro = tk.Frame(self.aba_alertas, bg=self.COR_CARD)
        frame_filtro.pack(fill="x", padx=16, pady=14)

        tk.Label(
            frame_filtro,
            text="Janela preventiva de vencimento (dias):",
            bg=self.COR_CARD,
            fg=self.COR_TEXTO,
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(0, 8))

        self.entry_dias_alerta = ttk.Entry(frame_filtro, width=8, font=("Segoe UI", 10, "bold"))
        self.entry_dias_alerta.insert(0, "30")
        self.entry_dias_alerta.pack(side="left", padx=5)

        ttk.Button(
            frame_filtro,
            text="Atualizar Monitoramento",
            style="Primary.TButton",
            command=self.atualizar_alertas,
        ).pack(side="left", padx=12)

        # Tabela de Alertas
        colunas_alerta = ("severidade", "medicamento", "lote", "quantidade", "validade")
        self.tree_alertas = ttk.Treeview(
            self.aba_alertas, columns=colunas_alerta, show="headings"
        )
        for col, texto, largura in [
            ("severidade", "Nível de Alerta", 160),
            ("medicamento", "Medicamento", 260),
            ("lote", "Código do Lote", 140),
            ("quantidade", "Qtd. em Risco", 120),
            ("validade", "Data de Validade", 140),
        ]:
            self.tree_alertas.heading(col, text=texto)
            self.tree_alertas.column(col, width=largura, anchor="center")

        self.tree_alertas.tag_configure("vencido", background="#FDEDEC", foreground="#922B21")
        self.tree_alertas.tag_configure("alerta", background="#FEF9E7", foreground="#9A7D0A")
        self.tree_alertas.tag_configure("ok", background="#EAFAF1", foreground="#1E8449")

        self.tree_alertas.pack(fill="both", expand=True, padx=16, pady=(0, 14))

    # ---------------- RODAPÉ DE STATUS ----------------
    def _montar_rodape(self):
        footer = tk.Frame(self.root, bg="#E5E7EB", height=28)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.var_status_rodape = tk.StringVar(value="Sistema pronto • Banco SQLite conectado via Django ORM")
        tk.Label(
            footer,
            textvariable=self.var_status_rodape,
            bg="#E5E7EB",
            fg="#374151",
            font=("Segoe UI", 9),
        ).pack(side="left", padx=20)

    # ---------------- AÇÕES E INTEGRAÇÃO DJANGO ----------------
    def salvar_medicamento(self):
        nome = self.entry_med_nome.get().strip()
        principio = self.entry_med_principio.get().strip()

        if not nome or not principio:
            messagebox.showwarning("Campos Obrigatórios", "Informe o nome comercial e o princípio ativo.")
            return

        try:
            Medicamento.objects.create(nome=nome, principio_ativo=principio)
            self.entry_med_nome.delete(0, tk.END)
            self.entry_med_principio.delete(0, tk.END)
            self.atualizar_tudo()
            self.var_status_rodape.set(f"✔ Medicamento '{nome}' cadastrado com sucesso.")
            messagebox.showinfo("Cadastro Concluído", f"Medicamento '{nome}' adicionado ao catálogo!")
        except Exception as e:
            messagebox.showerror("Erro ao Cadastrar", f"Não foi possível salvar:\n{e}")

    def salvar_lote(self):
        med_nome = self.combo_lote_med.get()
        codigo = self.entry_codigo_lote.get().strip()
        qtd_str = self.entry_qtd_lote.get().strip()
        val_str = self.entry_validade.get().strip()

        if not all([med_nome, codigo, qtd_str, val_str]):
            messagebox.showwarning("Campos Obrigatórios", "Preencha todos os dados do lote.")
            return

        try:
            qtd = int(qtd_str)
            if qtd <= 0:
                raise ValueError("A quantidade deve ser maior que zero.")

            validade = datetime.strptime(val_str, "%Y-%m-%d").date()
            medicamento = Medicamento.objects.get(nome=med_nome)

            Lote.objects.create(
                medicamento=medicamento,
                codigo_lote=codigo,
                quantidade=qtd,
                validade=validade,
            )
            self.entry_codigo_lote.delete(0, tk.END)
            self.entry_qtd_lote.delete(0, tk.END)
            self.entry_validade.delete(0, tk.END)
            self.atualizar_tudo()
            self.var_status_rodape.set(f"✔ Lote '{codigo}' ({qtd} un.) registrado para {med_nome}.")
            messagebox.showinfo("Entrada Registrada", "Lote adicionado ao estoque com sucesso!")
        except ValueError as e:
            messagebox.showerror("Dados Inválidos", f"Verifique os valores informados:\n{e}")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def executar_baixa_fefo(self):
        med_nome = self.combo_saida_med.get()
        qtd_str = self.entry_qtd_saida.get().strip()

        if not med_nome or not qtd_str:
            messagebox.showwarning("Atenção", "Selecione o medicamento e informe a quantidade de saída.")
            return

        try:
            qtd = int(qtd_str)
            medicamento = Medicamento.objects.get(nome=med_nome)
            medicamento.dar_baixa_fefo(qtd)

            self.entry_qtd_saida.delete(0, tk.END)
            self.atualizar_tudo()
            self.var_status_rodape.set(f"✔ Baixa FEFO realizada: -{qtd} un. de {med_nome}.")
            messagebox.showinfo(
                "Baixa FEFO Concluída",
                f"Saída de {qtd} unidade(s) de '{med_nome}' efetuada priorizando os vencimentos mais próximos.",
            )
        except ValueError as e:
            messagebox.showerror("Operação Bloqueada", str(e))
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def atualizar_tudo(self):
        medicamentos = list(Medicamento.objects.all().order_by("nome"))
        nomes = [m.nome for m in medicamentos]
        self.combo_saida_med["values"] = nomes
        self.combo_lote_med["values"] = nomes

        for item in self.tree_lotes.get_children():
            self.tree_lotes.delete(item)

        lotes_ativos = list(Lote.objects.select_related("medicamento").filter(quantidade__gt=0))

        total_unidades = 0
        qtd_atencao = 0
        qtd_vencidos = 0

        for idx, lote in enumerate(lotes_ativos):
            total_unidades += lote.quantidade

            if lote.esta_vencido:
                status = "✖ VENCIDO"
                tag = "vencido"
                qtd_vencidos += 1
            elif lote.vence_em_breve(30):
                status = "⚠ VENCE EM BREVE"
                tag = "alerta"
                qtd_atencao += 1
            else:
                status = "✔ REGULAR"
                tag = "par" if idx % 2 == 0 else "impar"

            self.tree_lotes.insert(
                "",
                "end",
                tags=(tag,),
                values=(
                    f"#{lote.id:03d}",
                    lote.medicamento.nome,
                    lote.medicamento.principio_ativo,
                    lote.codigo_lote,
                    f"{lote.quantidade} un.",
                    lote.validade.strftime("%d/%m/%Y"),
                    status,
                ),
            )

        # Atualiza os cartões KPI no topo
        self.var_kpi_produtos.set(str(len(medicamentos)))
        self.var_kpi_unidades.set(str(total_unidades))
        self.var_kpi_atencao.set(str(qtd_atencao))
        self.var_kpi_vencidos.set(str(qtd_vencidos))

        self.atualizar_alertas()

    def atualizar_alertas(self):
        for item in self.tree_alertas.get_children():
            self.tree_alertas.delete(item)

        try:
            dias = int(self.entry_dias_alerta.get())
            if dias < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Valor Inválido", "Informe um número inteiro positivo de dias.")
            return

        encontrou = False
        for lote in Lote.objects.select_related("medicamento").filter(quantidade__gt=0):
            if lote.esta_vencido:
                self.tree_alertas.insert(
                    "",
                    "end",
                    tags=("vencido",),
                    values=(
                        "CRÍTICO • VENCIDO",
                        lote.medicamento.nome,
                        lote.codigo_lote,
                        f"{lote.quantidade} un.",
                        lote.validade.strftime("%d/%m/%Y"),
                    ),
                )
                encontrou = True
            elif lote.vence_em_breve(dias):
                self.tree_alertas.insert(
                    "",
                    "end",
                    tags=("alerta",),
                    values=(
                        f"ATENÇÃO • <= {dias} DIAS",
                        lote.medicamento.nome,
                        lote.codigo_lote,
                        f"{lote.quantidade} un.",
                        lote.validade.strftime("%d/%m/%Y"),
                    ),
                )
                encontrou = True

        if not encontrou:
            self.tree_alertas.insert(
                "",
                "end",
                tags=("ok",),
                values=("✔ TUDO CERTO", f"Nenhum lote vencido ou vencendo em {dias} dias", "-", "-", "-"),
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = MedControlApp(root)
    root.mainloop()
