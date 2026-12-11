# MedControl – Sistema de Gestão de Validade e Estoque Medicamentoso
**Projeto Computacional 1**  
**Autor:** Arthur de Miranda Benis (22612297)

## Como executar

1. Extraia o arquivo ZIP e abra o terminal dentro da pasta `medcontrol_project`.
2. Instale o Django (única dependência externa):
   ```bash
   pip install -r requirements.txt
   ```
3. Crie o banco de dados SQLite com as migrações:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
4. Execute a aplicação desktop em Tkinter:
   ```bash
   python interface_tkinter.py
   ```
