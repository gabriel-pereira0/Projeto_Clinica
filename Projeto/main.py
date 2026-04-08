import customtkinter as ctk
from tela_principal.tela import SistemaClinica

if __name__ == "__main__":
    root = ctk.CTk()
    app = SistemaClinica(root)
    root.mainloop() # tela_principal/tela.py