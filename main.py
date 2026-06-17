import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk


class Gestao:
    def __init__(self, banco):
        self.conn = sqlite3.connect(banco)
        self.criar_tabela_estoque()
        
    def criar_tabela_estoque(self):
        cursor = self.conn.cursor()
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS estoque (
                       id INTEGER PRIMARY KEY,
                       produto TEXT,
                       quantidade INTEGER)
                       ''')
        self.conn.commit()
    
    def adicionar_produtos (self, produto, quantidade):
        cursor = self.conn.cursor()
        cursor.execute(
                       "SELECT quantidade FROM estoque WHERE produto=? COLLATE NOCASE", (produto,)) 
        resultado = cursor.fetchone()
        if resultado:
            nova_quantidade = resultado[0] + quantidade
            cursor.execute("UPDATE estoque SET quantidade=? WHERE produto=? COLLATE NOCASE",
            (nova_quantidade, produto))
        else:
            cursor.execute(
                "INSERT INTO estoque (produto, quantidade) VALUES (?,?)", (produto, quantidade)
            )
        self.conn.commit()
        
    def remover_produto(self, produto,quantidade):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT quantidade FROM estoque WHERE produto=? COLLATE NOCASE", (produto,))
        resultado = cursor.fetchone()
        if resultado:
            estoque_atual = resultado[0]
            if estoque_atual >= quantidade:
                cursor.execute("UPDATE estoque SET quantidade=? WHERE produto=? COLLATE NOCASE", 
                               (estoque_atual - quantidade, produto))
                self.conn.commit()
                return True, f"{quantidade} unidade(s) de {produto} removida(s) com sucesso."
        
            else:
                return False, f"Quantidade insuficiente de {produto} em estoque."
        else:
            return False, f"{produto} não encontrado no estoque."
            
    def consultar_estoque(self, produto):
        cursor = self.conn.cursor()
        cursor.execute(
                       "SELECT quantidade FROM estoque WHERE produto=? COLLATE NOCASE", (produto,))
        resultado = cursor.fetchone()
        if resultado:
            return resultado[0]
        else:
            return 0
        
    def listar_produtos(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT produto, quantidade FROM estoque")
        produtos = cursor.fetchall()
        return produtos
       
    
class InterfaceEstoque:
    def __init__(self, root, sistema_gestao):
        self.sistema = sistema_gestao
        self.root = root
        self.root.title("Controle de Estoque")
        self.root.geometry("500x450")
        
        # INPUTS DA GUI 
        tk.Label(root, text="Produto:", font=("Arial", 11)).pack(pady=5)
        self.entry_produto = tk.Entry(root, font=("Arial", 11), width=30)
        self.entry_produto.pack()
        
        tk.Label(root, text="Quantidade:", font=("Arial", 11)).pack(pady=5)
        self.entry_quantidade = tk.Entry(root, font=("Arial", 11), width=30)
        self.entry_quantidade.pack()
        # CRIA BOTÃO DE AÇÃO 
        
        frame_botao = tk.Frame(root)
        frame_botao.pack(pady=15)
        
        tk.Button(frame_botao, text="Adicionar", bg="#4CAF50", fg="white", width=12, command=self.acao_adicionar).grid(row=0, column=0, padx=5)
        tk.Button(frame_botao, text="Remover", bg="#f44336", fg="white", width=12, command=self.acao_remover).grid(row=0, column=1, padx=5)
        tk.Button(frame_botao, text="Consultar", bg="#2196F3", fg="white", width=12, command=self.acao_consultar).grid(row=0, column=2, padx=5)
        
        #TABELA PARA LISTAR PRODUTOS
        tk.Label(root, text="Produtos no Estoque:", font=("Arial", 11, "bold")).pack(pady=5)
        self.tabela = ttk.Treeview(root, columns=("Produto", "Quantidade"), show="headings", height=8)
        self.tabela.heading("Produto", text="Produto")
        self.tabela.heading("Quantidade", text="Quantidade em Estoque")
        self.tabela.pack(pady=5, fill="x", padx=20)
        
        self.atualizar_tabela()
        
        # CAPTURA DOS INPUTS
        
    def obter_dados_inputs(self):
        produto = self.entry_produto.get().strip()
        quantidade_texto = self.entry_quantidade.get().strip()
        return produto, quantidade_texto
    
    def limpar_inputs(self):
        self.entry_produto.delete(0,  tk.END)
        self.entry_quantidade.delete(0, tk.END)
    
    def atualizar_tabela(self):
        for linha in self.tabela.get_children():
            self.tabela.delete(linha)
        
        for produto, quantidade in self.sistema.listar_produtos():
            self.tabela.insert("", tk.END, values=(produto, quantidade)) 
            
    # FUNÇÕES DISPARADAS PELOS BOTÕES
    
    def acao_adicionar(self):
        produto, qtd_texto = self.obter_dados_inputs()
        if not produto or not qtd_texto:
            messagebox.showwarning("Aviso", "Preencha todos os campos!")
            return
        
        try:
            quantidade = int(qtd_texto)
            self.sistema.adicionar_produtos(produto, quantidade)
            messagebox.showinfo("Sucesso",f"{produto} adicionado com sucesso")
            self.limpar_inputs()
            self.atualizar_tabela()
        except ValueError:
            messagebox.showerror("Erro", "A quantidade deve ser um número inteiro!")
            
    def acao_remover(self):
        produto, qtd_texto = self.obter_dados_inputs()
        if not produto or not qtd_texto:
            messagebox.showwarning("Aviso", "Preencha todos os campos para remover!")
            return
        try:
            quantidade = int(qtd_texto)
            sucesso, mensagem = self.sistema.remover_produto(produto, quantidade)
            if sucesso:
                messagebox.showinfo("Sucesso", mensagem)
                self.limpar_inputs()
                self.atualizar_tabela()
                
            else:
                messagebox.showwarning("Atenção", mensagem)
        except ValueError:
            messagebox.showerror("Erro", "A quantidade de ser um número inteiro!")
            
    def acao_consultar(self):
        produto, _ = self.obter_dados_inputs()
        if not produto:
            messagebox.showwarning("Aviso", "Digite o nome do produto no campo 'Produto'")
            return
        qtd = self.sistema.consultar_estoque(produto)
        messagebox.showinfo("Consulta", f"O produto '{produto}' possui {qtd} unidades em estoque")


if __name__ == "__main__":  
    sistema = Gestao("estoque.db")
    
    janela_principal = tk.Tk()
    
    app =InterfaceEstoque(janela_principal, sistema)
    
    janela_principal.mainloop()


    
