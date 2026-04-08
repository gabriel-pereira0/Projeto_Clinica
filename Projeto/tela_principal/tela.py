import customtkinter as ctk
from tkinter import messagebox
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime

from db_clinica.comandos_pacientes import SistemaClinica as sis_clinica


class SistemaClinica:
    def __init__(self, root):
        self.root = root
        self.root.title("Clínica Vida+")
        self.root.geometry("400x350")
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        # AJUSTE: instanciar a classe de banco de dados
        self.db = sis_clinica(root)

        # Frame principal
        self.frame = ctk.CTkFrame(master=root)
        self.frame.pack(pady=20, padx=20, fill="both", expand=True)

        self.label = ctk.CTkLabel(master=self.frame, text="Sistema Clínica Vida+", font=("Arial", 20))
        self.label.pack(pady=10)

        # Botões principais
        ctk.CTkButton(master=self.frame, text="Cadastrar Paciente", command=self.cadastrar_paciente).pack(pady=5)
        ctk.CTkButton(master=self.frame, text="Listar Pacientes", command=self.listar_pacientes).pack(pady=5)
        ctk.CTkButton(master=self.frame, text="Agendar Consulta", command=self.form_agendar_consulta).pack(pady=5)
        ctk.CTkButton(master=self.frame, text="Listar Agendamentos", command=self.listar_agendamentos).pack(pady=5)

    # -------- FORMULÁRIO DE CADASTRO --------
    def cadastrar_paciente(self):
        form = ctk.CTkToplevel(self.root)
        form.title("Cadastrar Paciente")
        form.geometry("300x280")
        form.resizable(False, False)

        # Mantém a janela em primeiro plano
        form.transient(self.root)
        form.grab_set()
        form.focus_force()
        form.lift()

        # Nome
        ctk.CTkLabel(form, text="Nome:").pack(pady=5)
        entry_nome = ctk.CTkEntry(form)
        entry_nome.pack(pady=5)

        # Idade (apenas números)
        ctk.CTkLabel(form, text="Idade:").pack(pady=5)
        vcmd = (form.register(lambda P: P.isdigit() or P == ""), "%P")
        entry_idade = ctk.CTkEntry(form, validate="key", validatecommand=vcmd)
        entry_idade.pack(pady=5)

        # Telefone (formato automático)
        ctk.CTkLabel(form, text="Telefone:").pack(pady=5)
        entry_tel = ctk.CTkEntry(form)
        entry_tel.pack(pady=5)

        def formatar_telefone(_event):  # AJUSTE: trocado event -> _event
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

        # Função salvar
        def salvar():
            nome = entry_nome.get()
            idade = entry_idade.get()
            telefone = entry_tel.get()
            if nome and idade.isdigit() and telefone:
                # AJUSTE: usar self.db.cursor e self.db.conn
                self.db.cursor.execute(
                    "INSERT INTO pacientes (nome, idade, telefone) VALUES (?, ?, ?)",
                    (nome, int(idade), telefone)
                )
                self.db.conn.commit()
                messagebox.showinfo("Sucesso", "Paciente cadastrado com sucesso!")
                form.destroy()
            else:
                messagebox.showwarning("Erro", "Preencha todos os campos corretamente.")

        ctk.CTkButton(form, text="Salvar", command=salvar).pack(pady=10)

    # -------- FORMULÁRIO DE AGENDAMENTO --------
    def form_agendar_consulta(self):
        form = ctk.CTkToplevel(self.root)
        form.title("Agendar Consulta")
        form.geometry("400x400")
        form.resizable(False, False)

        # Campo de busca
        ctk.CTkLabel(form, text="Buscar Paciente (ID ou Nome):").pack(pady=5)
        entry_busca = ctk.CTkEntry(form)
        entry_busca.pack(pady=5)

        # Lista de resultados
        lista_var = ctk.StringVar(value=[])
        lista_pacientes = ctk.CTkOptionMenu(form, variable=lista_var, values=[])
        lista_pacientes.pack(pady=5)

        def atualizar_lista():
            termo = entry_busca.get()
            resultados = self.db.buscar_pacientes(termo)
            if resultados:
                # Mostra padronizado: "ID - Nome (idade anos) - telefone"
                valores = [f"{p[0]} - {p[1]} ({p[2]} anos) - {p[3]}" for p in resultados]
                lista_pacientes.configure(values=valores)
                lista_var.set(valores[0])
            else:
                lista_pacientes.configure(values=["Nenhum encontrado"])
                lista_var.set("Nenhum encontrado")

        ctk.CTkButton(form, text="Pesquisar", command=atualizar_lista).pack(pady=5)

        # Seleção de data
        ctk.CTkLabel(form, text="Data:").pack(pady=5)
        entry_data = DateEntry(form, date_pattern="dd-mm-yyyy", width=18)
        entry_data.pack(pady=5)

        # Seleção de horário
        ctk.CTkLabel(form, text="Horário:").pack(pady=5)
        horario_var = ctk.StringVar(value="")
        entry_horario = ctk.CTkOptionMenu(form, variable=horario_var, values=[])
        entry_horario.pack(pady=5)

        def atualizar_horarios(_event):
            data = entry_data.get_date().strftime("%Y-%m-%d")
            novos = self.db.gerar_horarios_disponiveis(data)
            entry_horario.configure(values=novos)
            if novos:
                horario_var.set(novos[0])
            else:
                horario_var.set("")

        entry_data.bind("<<DateEntrySelected>>", atualizar_horarios)

        def salvar():
            paciente_selecionado = lista_var.get()
            if "Nenhum encontrado" in paciente_selecionado or not paciente_selecionado:
                messagebox.showwarning("Erro", "Selecione um paciente válido.")
                return

            paciente_id = paciente_selecionado.split(" - ")[0]  # pega o ID antes do hífen
            data = entry_data.get_date().strftime("%Y-%m-%d")
            horario = horario_var.get()

            ok, msg = self.db.salvar_agendamento(paciente_id, data, horario)
            if ok:
                messagebox.showinfo("Sucesso", msg)
                form.destroy()
            else:
                messagebox.showwarning("Erro", msg)

        ctk.CTkButton(form, text="Salvar", command=salvar).pack(pady=10)


    # -------- LISTAGENS --------

    def listar_pacientes(self):
        form = ctk.CTkToplevel(self.root)
        form.title("Lista de Pacientes")
        form.geometry("500x300")
        form.resizable(False, False)

        # Treeview para tabela
        colunas = ("ID", "Nome", "Idade", "Telefone")
        tree = ttk.Treeview(form, columns=colunas, show="headings")

        # Cabeçalhos
        for col in colunas:
            tree.heading(col, text=col, anchor="center")   # título centralizado
            tree.column(col, width=120, anchor="center")   # conteúdo centralizado


        tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Buscar dados no banco
        self.db.cursor.execute("SELECT * FROM pacientes")
        pacientes = self.db.cursor.fetchall()

        # Inserir dados na tabela
        for p in pacientes:
            tree.insert("", "end", values=(p[0], p[1], p[2], p[3]))

        if not pacientes:
            messagebox.showinfo("Lista", "Nenhum paciente cadastrado.")

    def listar_agendamentos(self):
        form = ctk.CTkToplevel(self.root)
        form.title("Lista de Agendamentos")
        form.geometry("600x300")
        form.resizable(False, False)

        # Definição das colunas
        colunas = ("ID", "Paciente", "Data", "Horário")
        tree = ttk.Treeview(form, columns=colunas, show="headings")

        # Cabeçalhos e centralização
        for col in colunas:
            tree.heading(col, text=col, anchor="center")   # título centralizado
            tree.column(col, width=140, anchor="center")   # conteúdo centralizado

        tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Buscar dados no banco
        self.db.cursor.execute("""
            SELECT a.id, p.nome, a.data, a.horario
            FROM agendamentos a
            JOIN pacientes p ON a.paciente_id = p.id
        """)
        agendamentos = self.db.cursor.fetchall()

        # Inserir dados na tabela
        for a in agendamentos:
            # AJUSTE: converter data para formato DD-MM-AAAA
            data_formatada = datetime.strptime(a[2], "%Y-%m-%d").strftime("%d-%m-%Y")
            tree.insert("", "end", values=(a[0], a[1], data_formatada, a[3]))

        if not agendamentos:
            messagebox.showinfo("Agendamentos", "Nenhum agendamento encontrado.")


# Execução
if __name__ == "__main__":
    root = ctk.CTk()
    app = SistemaClinica(root)
    root.mainloop()