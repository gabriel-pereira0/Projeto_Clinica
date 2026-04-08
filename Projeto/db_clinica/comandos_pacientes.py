import sqlite3
import customtkinter as ctk
from tkinter import messagebox
from tkcalendar import DateEntry   # AJUSTE: calendário para seleção de datas

class SistemaClinica:
    def __init__(self, root):
        self.root = root
        self.conn = sqlite3.connect('clinica.db')
        self.cursor = self.conn.cursor()

        # AJUSTE: ativar integridade referencial (foreign keys)
        self.conn.execute("PRAGMA foreign_keys = ON")

        # AJUSTE: chamar criação das tabelas direto no construtor
        self.criar_tabelas()

    def criar_tabelas(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            idade INTEGER NOT NULL,
            telefone TEXT NOT NULL
        )
        """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente_id INTEGER NOT NULL,
            data TEXT NOT NULL,
            horario TEXT NOT NULL,
            UNIQUE(data, horario),
            FOREIGN KEY(paciente_id) REFERENCES pacientes(id)
        )
        """)
        self.conn.commit()

    # -------- FORMULÁRIO DE CADASTRO --------
    def cadastrar_paciente(self):
        form = ctk.CTkToplevel(self.root)
        form.title("Cadastrar Paciente")
        form.geometry("300x250")

        ctk.CTkLabel(form, text="Nome:").pack(pady=5)
        entry_nome = ctk.CTkEntry(form)
        entry_nome.pack(pady=5)

        # AJUSTE: idade só aceita números
        ctk.CTkLabel(form, text="Idade:").pack(pady=5)
        vcmd = (form.register(lambda P: P.isdigit() or P == ""), "%P")
        entry_idade = ctk.CTkEntry(form, validate="key", validatecommand=vcmd)
        entry_idade.pack(pady=5)

        # AJUSTE: telefone com máscara automática
        ctk.CTkLabel(form, text="Telefone:").pack(pady=5)
        entry_tel = ctk.CTkEntry(form)
        entry_tel.pack(pady=5)

        def formatar_telefone(_event):
            texto = entry_tel.get()
            numeros = "".join(filter(str.isdigit, texto))
            formatado = ""
            if len(numeros) >= 2:
                formatado += f"({numeros[:2]}) "
            if len(numeros) >= 7:
                formatado += f"{numeros[2:7]}-{numeros[7:11]}"
            elif len(numeros) > 2:
                formatado += numeros[2:]
            entry_tel.delete(0, "end")
            entry_tel.insert(0, formatado)

        entry_tel.bind("<KeyRelease>", formatar_telefone)

        def salvar():
            nome = entry_nome.get()
            idade = entry_idade.get()
            telefone = entry_tel.get()
            if nome and idade.isdigit() and telefone:
                self.cursor.execute(
                    "INSERT INTO pacientes (nome, idade, telefone) VALUES (?, ?, ?)",
                    (nome, int(idade), telefone)
                )
                self.conn.commit()
                messagebox.showinfo("Sucesso", "Paciente cadastrado com sucesso!")
                form.destroy()
            else:
                messagebox.showwarning("Erro", "Preencha todos os campos corretamente.")

        ctk.CTkButton(form, text="Salvar", command=salvar).pack(pady=10)

    # -------- FORMULÁRIO DE AGENDAMENTO --------

    def gerar_horarios_disponiveis(self, data):
        # cria lista de horários de 30 em 30 min entre 09:00 e 17:00
        horarios = []
        hora, minuto = 9, 0
        while hora < 17 or (hora == 17 and minuto == 0):
            horarios.append(f"{hora:02d}:{minuto:02d}")
            minuto += 30
            if minuto == 60:
                minuto = 0
                hora += 1

        # remove horários já ocupados
        self.cursor.execute("SELECT horario FROM agendamentos WHERE data = ?", (data,))
        ocupados = [h[0] for h in self.cursor.fetchall()]
        return [h for h in horarios if h not in ocupados]

    def salvar_agendamento(self, paciente_id, data, horario):
        try:
            self.cursor.execute(
                "INSERT INTO agendamentos (paciente_id, data, horario) VALUES (?, ?, ?)",
                (int(paciente_id), data, horario)
            )
            self.conn.commit()
            return True, "Consulta agendada com sucesso!"
        except sqlite3.IntegrityError:
            return False, "Horário já ocupado nesse dia!"
        except ValueError:
            return False, "ID do paciente inválido."



     # -------- LISTAGENS --------
    def listar_pacientes(self):
        self.cursor.execute("SELECT * FROM pacientes")
        pacientes = self.cursor.fetchall()
        if not pacientes:
            messagebox.showinfo("Lista", "Nenhum paciente cadastrado.")
            return
        lista = "\n".join([f"{p[0]} - {p[1]} ({p[2]} anos) - {p[3]}" for p in pacientes])
        messagebox.showinfo("Pacientes", lista)

    def listar_agendamentos(self):
        self.cursor.execute("""
        SELECT a.id, p.nome, a.data, a.horario 
        FROM agendamentos a 
        JOIN pacientes p ON a.paciente_id = p.id
        """)
        agendamentos = self.cursor.fetchall()
        if not agendamentos:
            messagebox.showinfo("Agendamentos", "Nenhum agendamento encontrado.")
            return
        lista = "\n".join([f"{a[0]} - {a[1]} em {a[2]} às {a[3]}" for a in agendamentos])
        messagebox.showinfo("Agendamentos", lista)

     # -------- BUSCAR --------
     
    def buscar_pacientes(self, termo):
            """
            Busca pacientes por ID ou nome.
            Retorna lista de tuplas (id, nome, idade, telefone).
            """
            try:
                # Se for número, busca por ID
                if termo.isdigit():
                    self.cursor.execute("SELECT id, nome, idade, telefone FROM pacientes WHERE id = ?", (int(termo),))
                else:
                    # Busca por nome (parcial)
                    self.cursor.execute("SELECT id, nome, idade, telefone FROM pacientes WHERE nome LIKE ?", (f"%{termo}%",))
                return self.cursor.fetchall()
            except Exception as e:
                print("Erro na busca:", e)
                return []

    #------- FECHAR CONEXÃO --------
    def fechar_conexao(self):
        self.conn.close()
