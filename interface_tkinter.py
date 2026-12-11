import os
import sys
import django
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

# Inicializa o ambiente Django antes de importar os models
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medcontrol_backend.settings')
django.setup()

from estoque.models import Medicamento, Lote


class MedControlApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("MedControl - Gestão de Validade e Estoque (FEFO)")
        self.root.geometry("820x560")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.aba_estoque = ttk.Frame(self.notebook)
        self.aba_cadastro = ttk.Frame(self.notebook)
        self.aba_alertas = ttk.Frame(self.notebook)

        self.notebook.add(self.aba_estoque, text="Estoque & Baixa FEFO")
        self.notebook.add(self.aba_cadastro, text="Cadastrar Produto / Lote")
        self.notebook.add(self.aba_alertas, text="Alertas de Validade")

        self._montar_aba_estoque()
        self._montar_aba_cadastro()
        self._montar_aba_alertas()
        self.atualizar_tudo()

    # ---------------- ABA 1: ESTOQUE E BAIXA FEFO ----------------
    def _montar_aba_estoque(self):
        frame_topo = ttk.LabelFrame(self.aba_estoque, text="Saída Automática (FEFO)")
        frame_topo.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_topo, text="Medicamento:").grid(row=0, column=0, padx=5, pady=8)
        self.combo_saida_med = ttk.Combobox(frame_topo, state="readonly", width=30)
        self.combo_saida_med.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(frame_topo, text="Qtd. Saída:").grid(row=0, column=2, padx=5, pady=8)
        self.entry_qtd_saida = ttk.Entry(frame_topo, width=10)
        self.entry_qtd_saida.grid(row=0, column=3, padx=5, pady=8)

        btn_baixar = ttk.Button(
            frame_topo, text="Realizar Baixa FEFO", command=self.executar_baixa_fefo
        )
        btn_baixar.grid(row=0, column=4, padx=10, pady=8)

        # Tabela de lotes
        colunas = ("id", "medicamento", "lote", "quantidade", "validade", "status")
        self.tree_lotes = ttk.Treeview(
            self.aba_estoque, columns=colunas, show="headings", height=15
        )
        for col, texto, largura in [
            ("id", "ID", 40),
            ("medicamento", "Medicamento", 220),
            ("lote", "Lote", 110),
            ("quantidade", "Qtd.", 80),
            ("validade", "Validade", 110),
            ("status", "Situação", 150),
        ]:
            self.tree_lotes.heading(col, text=texto)
            self.tree_lotes.column(col, width=largura, anchor="center")

        self.tree_lotes.pack(fill="both", expand=True, padx=10, pady=5)

    # ---------------- ABA 2: CADASTROS ----------------
    def _montar_aba_cadastro(self):
        # Bloco 1: Novo Medicamento
        frame_med = ttk.LabelFrame(self.aba_cadastro, text="1. Cadastrar Novo Medicamento")
        frame_med.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_med, text="Nome Comercial:").grid(row=0, column=0, padx=5, pady=8)
        self.entry_med_nome = ttk.Entry(frame_med, width=28)
        self.entry_med_nome.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(frame_med, text="Princípio Ativo:").grid(row=0, column=2, padx=5, pady=8)
        self.entry_med_principio = ttk.Entry(frame_med, width=28)
        self.entry_med_principio.grid(row=0, column=3, padx=5, pady=8)

        ttk.Button(
            frame_med, text="Salvar Medicamento", command=self.salvar_medicamento
        ).grid(row=0, column=4, padx=10, pady=8)

        # Bloco 2: Novo Lote
        frame_lote = ttk.LabelFrame(self.aba_cadastro, text="2. Adicionar Lote ao Estoque")
        frame_lote.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_lote, text="Medicamento:").grid(row=0, column=0, padx=5, pady=8)
        self.combo_lote_med = ttk.Combobox(frame_lote, state="readonly", width=26)
        self.combo_lote_med.grid(row=0, column=1, padx=5, pady=8)

        ttk.Label(frame_lote, text="Código do Lote:").grid(row=0, column=2, padx=5, pady=8)
        self.entry_codigo_lote = ttk.Entry(frame_lote, width=18)
        self.entry_codigo_lote.grid(row=0, column=3, padx=5, pady=8)

        ttk.Label(frame_lote, text="Quantidade:").grid(row=1, column=0, padx=5, pady=8)
        self.entry_qtd_lote = ttk.Entry(frame_lote, width=15)
        self.entry_qtd_lote.grid(row=1, column=1, sticky="w", padx=5, pady=8)

        ttk.Label(frame_lote, text="Validade (AAAA-MM-DD):").grid(row=1, column=2, padx=5, pady=8)
        self.entry_validade = ttk.Entry(frame_lote, width=18)
        self.entry_validade.grid(row=1, column=3, padx=5, pady=8)

        ttk.Button(
            frame_lote, text="Adicionar Lote", command=self.salvar_lote
        ).grid(row=1, column=4, padx=10, pady=8)

    # ---------------- ABA 3: ALERTAS DE VENCIMENTO ----------------
    def _montar_aba_alertas(self):
        frame_filtro = ttk.Frame(self.aba_alertas)
        frame_filtro.pack(fill="x", padx=10, pady=10)

        ttk.Label(frame_filtro, text="Janela de alerta (dias):").pack(side="left", padx=5)
        self.entry_dias_alerta = ttk.Entry(frame_filtro, width=8)
        self.entry_dias_alerta.insert(0, "30")
        self.entry_dias_alerta.pack(side="left", padx=5)

        ttk.Button(
            frame_filtro, text="Verificar Alertas", command=self.atualizar_alertas
        ).pack(side="left", padx=10)

        self.lista_alertas = tk.Listbox(self.aba_alertas, font=("Consolas", 10))
        self.lista_alertas.pack(fill="both", expand=True, padx=10, pady=5)

    # ---------------- AÇÕES E INTEGRAÇÃO DJANGO ----------------
    def salvar_medicamento(self):
        nome = self.entry_med_nome.get().strip()
        principio = self.entry_med_principio.get().strip()

        if not nome or not principio:
            messagebox.showwarning("Aviso", "Preencha nome e princípio ativo.")
            return

        try:
            Medicamento.objects.create(nome=nome, principio_ativo=principio)
            self.entry_med_nome.delete(0, tk.END)
            self.entry_med_principio.delete(0, tk.END)
            self.atualizar_tudo()
            messagebox.showinfo("Sucesso", f"Medicamento '{nome}' cadastrado!")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível cadastrar: {e}")

    def salvar_lote(self):
        med_nome = self.combo_lote_med.get()
        codigo = self.entry_codigo_lote.get().strip()
        qtd_str = self.entry_qtd_lote.get().strip()
        val_str = self.entry_validade.get().strip()

        if not all([med_nome, codigo, qtd_str, val_str]):
            messagebox.showwarning("Aviso", "Preencha todos os campos do lote.")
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
            messagebox.showinfo("Sucesso", "Lote registrado com sucesso!")
        except ValueError as e:
            messagebox.showerror("Dados Inválidos", f"Verifique os valores informados:\n{e}")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def executar_baixa_fefo(self):
        med_nome = self.combo_saida_med.get()
        qtd_str = self.entry_qtd_saida.get().strip()

        if not med_nome or not qtd_str:
            messagebox.showwarning("Aviso", "Selecione um medicamento e informe a quantidade.")
            return

        try:
            qtd = int(qtd_str)
            medicamento = Medicamento.objects.get(nome=med_nome)
            medicamento.dar_baixa_fefo(qtd)

            self.entry_qtd_saida.delete(0, tk.END)
            self.atualizar_tudo()
            messagebox.showinfo(
                "Baixa FEFO Concluída",
                f"Saída de {qtd} unidade(s) de '{med_nome}' processada pelos lotes mais próximos do vencimento.",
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

        for lote in Lote.objects.select_related("medicamento").filter(quantidade__gt=0):
            if lote.esta_vencido:
                status = "VENCIDO"
            elif lote.vence_em_breve(30):
                status = "VENCE EM BREVE"
            else:
                status = "OK"

            self.tree_lotes.insert(
                "",
                "end",
                values=(
                    lote.id,
                    lote.medicamento.nome,
                    lote.codigo_lote,
                    lote.quantidade,
                    lote.validade.strftime("%d/%m/%Y"),
                    status,
                ),
            )

        self.atualizar_alertas()

    def atualizar_alertas(self):
        self.lista_alertas.delete(0, tk.END)
        try:
            dias = int(self.entry_dias_alerta.get())
            if dias < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Informe um número inteiro positivo de dias.")
            return

        encontrou = False
        for lote in Lote.objects.select_related("medicamento").filter(quantidade__gt=0):
            if lote.esta_vencido:
                self.lista_alertas.insert(
                    tk.END,
                    f"[VENCIDO] {lote.medicamento.nome} | Lote: {lote.codigo_lote} | Qtd: {lote.quantidade} | Val: {lote.validade}",
                )
                encontrou = True
            elif lote.vence_em_breve(dias):
                self.lista_alertas.insert(
                    tk.END,
                    f"[ALERTA <= {dias}d] {lote.medicamento.nome} | Lote: {lote.codigo_lote} | Qtd: {lote.quantidade} | Val: {lote.validade}",
                )
                encontrou = True

        if not encontrou:
            self.lista_alertas.insert(tk.END, f"Nenhum lote vencido ou vencendo nos próximos {dias} dias.")


if __name__ == "__main__":
    root = tk.Tk()
    app = MedControlApp(root)
    root.mainloop()