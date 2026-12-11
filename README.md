# MedControl – Sistema de Gestão de Validade e Estoque Medicamentoso

**Projeto Computacional 1**  
**Autor:** Arthur de Miranda Benis  
**Matrícula:** 22612297  

---

## 📋 Sobre o Projeto

O **MedControl** é uma aplicação desktop desenvolvida em Python para o controle de estoque e monitoramento de validade de medicamentos em farmácias e postos de saúde. 

O sistema resolve o problema do descarte por vencimento ao gerenciar múltiplos lotes por medicamento e automatizar a saída de itens por meio do algoritmo **FEFO** (*First Expired, First Out* — primeiro que vence, primeiro que sai), além de emitir alertas preventivos customizáveis.

---

## 🏗️ Arquitetura e Tecnologias

A aplicação utiliza uma arquitetura híbrida simplificada, unindo o **Django ORM (modo standalone)** como camada de persistência e regras de negócio ao **Tkinter** como interface gráfica desktop:

* **Linguagem:** Python 3.10+
* **Back-end / Persistência:** Django ORM + SQLite (`db.sqlite3`)
* **Front-end Desktop:** Tkinter (`tkinter` / `ttk`)
* **Conceitos Aplicados:**
  * Programação Orientada a Objetos (Herança de `models.Model` e `tk.Tk`, Encapsulamento via `@property`, Composição e Métodos de Domínio).
  * Transações Atômicas (`transaction.atomic()`) para integridade na baixa de estoque.
  * Manipulação de Datas (`datetime.date`, `timedelta`).
  * Validação de Dados e Tratamento de Exceções (`ValidationError`, `ValueError`).

---

## 📊 Diagrama de Classes

```mermaid
classDiagram
    direction LR

    class Medicamento {
        +int id
        +str nome
        +str principio_ativo
        +int estoque_total() property
        +dar_baixa_fefo(quantidade_saida: int) void
        +__str__() str
    }

    class Lote {
        +int id
        +Medicamento medicamento
        +str codigo_lote
        +int quantidade
        +date validade
        +bool esta_vencido() property
        +vence_em_breve(dias: int) bool
        +clean() void
        +save() void
        +__str__() str
    }

    class MedControlApp {
        -Tk root
        -Notebook notebook
        -Treeview tree_lotes
        -Listbox lista_alertas
        +salvar_medicamento() void
        +salvar_lote() void
        +executar_baixa_fefo() void
        +atualizar_tudo() void
        +atualizar_alertas() void
        -_montar_aba_estoque() void
        -_montar_aba_cadastro() void
        -_montar_aba_alertas() void
    }

    Medicamento "1" *-- "0..*" Lote : possui (lotes)
    MedControlApp ..> Medicamento : gerencia e executa FEFO
    MedControlApp ..> Lote : consulta e cadastra
```

---

## 📁 Estrutura de Diretórios

```text
medcontrol_project/
├── manage.py                  # Utilitário CLI do Django
├── interface_tkinter.py       # Interface gráfica desktop (Tkinter)
├── requirements.txt           # Dependências do projeto (Django)
├── README.md                  # Documentação e diagrama de classes
├── medcontrol_backend/        # Configurações centrais do Django
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── estoque/                   # Aplicação de domínio (Models e Regras FEFO)
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    └── models.py
```

---

## 🚀 Como Executar

1. **Acesse a pasta do projeto:**
   ```bash
   cd medcontrol_project
   ```

2. **Instale a dependência (Django):**
   ```bash
   pip install -r requirements.txt
   ```

3. **Crie o banco de dados SQLite e aplique as migrações:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Inicie a interface gráfica:**
   ```bash
   python interface_tkinter.py
   ```

---

## ⚙️ Funcionalidades Principais

* **Cadastro de Medicamentos e Lotes:** Permite registrar produtos e vincular múltiplos lotes com códigos e datas de validade distintas.
* **Baixa Automática FEFO:** Ao registrar uma saída, o sistema ordena os lotes disponíveis pela data de vencimento mais próxima e realiza o abatimento automático.
* **Alertas de Vencimento:** Exibe lotes já vencidos ou próximos do vencimento conforme uma janela de dias configurável pelo usuário.
* **Bloqueio de Inconsistências:** Impede o cadastro de quantidades negativas/nulas, datas mal formatadas e saídas superiores ao estoque disponível.
