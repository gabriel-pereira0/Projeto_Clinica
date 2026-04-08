pacientes = []
class OpcoesMenu:
        def cadastrar_paciente():
            try:
                nome = input("Nome do paciente: ").strip()
                idade = int(input("Idade: "))
                telefone = input("Telefone: ").strip()
                pacientes.append({"nome": nome, "idade": idade, "telefone": telefone})
                print("Paciente cadastrado com sucesso!\n")
            except ValueError:
                print("Erro: idade deve ser um número inteiro.\n")

        def ver_estatisticas():
            if not pacientes:
                print("Nenhum paciente cadastrado.\n")
                return
            total = len(pacientes)
            media = sum(p["idade"] for p in pacientes) / total
            mais_novo = min(pacientes, key=lambda x: x["idade"])
            mais_velho = max(pacientes, key=lambda x: x["idade"])
            print(f"Total de pacientes: {total}")
            print(f"Idade média: {media:.1f}")
            print(f"Mais novo: {mais_novo['nome']} ({mais_novo['idade']} anos)")
            print(f"Mais velho: {mais_velho['nome']} ({mais_velho['idade']} anos)\n")

        def buscar_paciente():
            nome = input("Digite o nome do paciente: ").strip().lower()
            encontrados = [p for p in pacientes if nome in p["nome"].lower()]
            if encontrados:
                for p in encontrados:
                    print(f"Nome: {p['nome']}, Idade: {p['idade']}, Telefone: {p['telefone']}")
            else:
                print("Paciente não encontrado.")
            print()

        def listar_pacientes():
            if not pacientes:
                print("Nenhum paciente cadastrado.\n")
                return
            for p in pacientes:
                print(f"Nome: {p['nome']}, Idade: {p['idade']}, Telefone: {p['telefone']}")
            print()

        def menu():
            while True:
                print("=== SISTEMA CLÍNICA VIDA+ ===")
                print("1. Cadastrar paciente")
                print("2. Ver estatísticas")
                print("3. Buscar paciente")
                print("4. Listar todos os pacientes")
                print("5. Sair")
                opcao = input("Escolha uma opção: ")
                print()
                if opcao == "1":
                    OpcoesMenu.cadastrar_paciente()
                elif opcao == "2":
                    OpcoesMenu.ver_estatisticas()
                elif opcao == "3":
                    OpcoesMenu.buscar_paciente()
                elif opcao == "4":
                    OpcoesMenu.listar_pacientes()
                elif opcao == "5":
                    print("Encerrando o sistema.")
                    break
                else:
                    print("Opção inválida. Tente novamente.\n")

        menu()
