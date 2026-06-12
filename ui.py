# ui.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from updater import check_for_updates
from models import Mesa
from utils import format_currency
from storage import save_data, load_data

class MioloApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Miolo - Vendas e Gestão")
        self.minsize(950, 550)

        self.menu = []
        self.history = []
        self.total = 0.0
        self.mesas = []
        self.selected_table = None
        self.mesa_buttons = {} 

        self.style = ttk.Style(self)
        self.style.configure("Mesa.TButton", padding=6)
        self.style.configure("SelectedMesa.TButton", background="#4CAF50", foreground="white")

        self.create_widgets()
        self.load_state() # <- Carrega os dados do JSON ao abrir
        self.update_clock()
        
        # Intercepta quando o usuário clica no "X" para fechar a janela
        check_for_updates(self) 
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def load_state(self):
        """Carrega os dados salvos no JSON. Se não houver, cria mesas padrão."""
        data = load_data()
        if data:
            self.menu = data.get("menu", [])
            self.history = data.get("history", [])
            self.total = sum(item["price"] for item in self.history)
            
            mesas_data = data.get("mesas", [])
            if mesas_data:
                for m_data in mesas_data:
                    mesa = Mesa.from_dict(m_data)
                    self.mesas.append(mesa)
                    
                    btn = ttk.Button(self.mesas_buttons_frame, text=mesa.label_text(), style="Mesa.TButton",
                                     command=lambda m=mesa: self.select_table(m.id))
                    btn.grid(row=0, column=mesa.id-1, padx=4, pady=4)
                    self.mesa_buttons[mesa.id] = btn
            
            self.refresh_menu_listbox()
            self.refresh_history_listbox()
            self.update_total_label()
            if self.mesas:
                self.select_table(self.mesas[0].id)
        else:
            # Primeira vez rodando (sem JSON)
            for i in range(4):
                self.create_table()
            if self.mesas:
                self.select_table(self.mesas[0].id)

    def save_state(self):
        """Salva a situação atual no arquivo JSON."""
        save_data(self.menu, self.history, self.mesas)

    def on_closing(self):
        """Salva uma última vez antes de fechar o app de vez."""
        self.save_state()
        self.destroy()

    def create_widgets(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        top_frame = ttk.Frame(self)
        top_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=8)
        self.datetime_label = ttk.Label(top_frame, text="", font=("Segoe UI", 12, "bold"))
        self.datetime_label.pack(side="left")

        # ================= ESQUERDA: CARDÁPIO =================
        card_frame = ttk.LabelFrame(self, text="Gestão de Cardápio")
        card_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        card_frame.columnconfigure(0, weight=1)
        card_frame.rowconfigure(0, weight=1)

        list_container = ttk.Frame(card_frame)
        list_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        list_container.columnconfigure(0, weight=1)
        list_container.rowconfigure(0, weight=1)

        self.menu_listbox = tk.Listbox(list_container, font=("Segoe UI", 11), activestyle='none', selectmode=tk.SINGLE)
        self.menu_listbox.grid(row=0, column=0, sticky="nsew")
        self.menu_listbox.bind("<<ListboxSelect>>", self.on_menu_select)

        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.menu_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.menu_listbox.configure(yscrollcommand=scrollbar.set)

        menu_actions_frame = ttk.Frame(card_frame)
        menu_actions_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        ttk.Button(menu_actions_frame, text="Criar Item", command=self.add_menu_item).pack(side="left", padx=2)
        ttk.Button(menu_actions_frame, text="Editar Preço", command=self.edit_menu_item).pack(side="left", padx=2)
        ttk.Button(menu_actions_frame, text="Excluir Item", command=self.delete_menu_item).pack(side="left", padx=2)

        launch_frame = ttk.Frame(card_frame)
        launch_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        launch_frame.columnconfigure(0, weight=1)

        self.selected_label = ttk.Label(launch_frame, text="Selecionado: nenhum", font=("Segoe UI", 10, "bold"), width=38)
        self.selected_label.grid(row=0, column=0, sticky="w", pady=5)

        include_btn = ttk.Button(launch_frame, text="🛒 Incluir na Mesa Selecionada", command=self.include_sold)
        include_btn.grid(row=0, column=1, sticky="e")

        # ================= DIREITA: MESAS E HISTÓRICO =================
        right_frame = ttk.Frame(self)
        right_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=5)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)

        mesas_frame = ttk.LabelFrame(right_frame, text="Controle de Mesas")
        mesas_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        mesas_frame.columnconfigure(0, weight=1)

        top_mesas = ttk.Frame(mesas_frame)
        top_mesas.pack(fill="x", padx=10, pady=10)

        ttk.Label(top_mesas, text="Nome / Cliente:", font=("Segoe UI", 10)).pack(side="left")
        self.client_entry = ttk.Entry(top_mesas, width=25)
        self.client_entry.pack(side="left", padx=10)

        ttk.Button(top_mesas, text="Criar Mesa", command=self.create_table_from_entry).pack(side="left")

        self.mesas_buttons_container = ttk.Frame(mesas_frame)
        self.mesas_buttons_container.pack(fill="x", padx=10, pady=5)
        
        canvas_mesas = tk.Canvas(self.mesas_buttons_container, height=60)
        canvas_mesas.pack(side="top", fill="x")
        scrollbar_mesas = ttk.Scrollbar(self.mesas_buttons_container, orient="horizontal", command=canvas_mesas.xview)
        scrollbar_mesas.pack(side="bottom", fill="x")
        canvas_mesas.configure(xscrollcommand=scrollbar_mesas.set)

        self.mesas_buttons_frame = ttk.Frame(canvas_mesas)
        canvas_mesas.create_window((0,0), window=self.mesas_buttons_frame, anchor="nw")
        self.mesas_buttons_frame.bind("<Configure>", lambda e: canvas_mesas.configure(scrollregion=canvas_mesas.bbox("all")))

        mesa_actions = ttk.Frame(mesas_frame)
        mesa_actions.pack(fill="x", padx=10, pady=10)
        
        ttk.Button(mesa_actions, text="Atribuir nome", command=self.assign_name_to_selected).pack(side="left", padx=2)
        ttk.Button(mesa_actions, text="Limpar nome", command=self.clear_selected_name).pack(side="left", padx=2)
        ttk.Button(mesa_actions, text="Limpar Vendas", command=self.clear_selected_sales).pack(side="right", padx=2)

        history_frame = ttk.LabelFrame(right_frame, text="Histórico Global de Vendas")
        history_frame.grid(row=1, column=0, sticky="nsew", pady=5)
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)

        self.history_listbox = tk.Listbox(history_frame, font=("Segoe UI", 10))
        self.history_listbox.grid(row=0, column=0, sticky="nsew", padx=10, pady=(10, 0))
        
        hist_scroll = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_listbox.yview)
        hist_scroll.grid(row=0, column=1, sticky="ns", pady=(10, 0))
        self.history_listbox.configure(yscrollcommand=hist_scroll.set)

        ttk.Button(history_frame, text="❌ Excluir Venda Selecionada", command=self.delete_selected_sale).grid(row=1, column=0, columnspan=2, pady=10, sticky="ew", padx=10)

        bottom_frame = ttk.Frame(right_frame)
        bottom_frame.grid(row=2, column=0, sticky="ew", pady=(5, 0))
        bottom_frame.columnconfigure(0, weight=1)

        self.total_label = ttk.Label(bottom_frame, text="Total Geral: R$ 0,00", font=("Segoe UI", 12, "bold"), foreground="green")
        self.total_label.grid(row=0, column=0, sticky="w")
        self.table_total_label = ttk.Label(bottom_frame, text="Total Mesa: R$ 0,00", font=("Segoe UI", 11))
        self.table_total_label.grid(row=1, column=0, sticky="w", pady=2)

        ttk.Button(bottom_frame, text="Exportar Extrato (.txt)", command=self.export_txt).grid(row=0, column=1, rowspan=2, sticky="e")

    def update_clock(self):
        now = datetime.now()
        self.datetime_label.config(text=f"Data e Hora: {now.strftime('%d/%m/%Y %H:%M:%S')}")
        self.after(1000, self.update_clock)

    # ================= GESTÃO DE CARDÁPIO =================
    def refresh_menu_listbox(self):
        self.menu_listbox.delete(0, tk.END)
        for name, price in self.menu:
            self.menu_listbox.insert(tk.END, f"{name} — {format_currency(price)}")
        self.selected_label.config(text="Selecionado: nenhum")

    def on_menu_select(self, event):
        sel = self.menu_listbox.curselection()
        if not sel: return
        idx = sel[0]
        name, price = self.menu[idx]
        self.selected_label.config(text=f"Selecionado: {name} — {format_currency(price)}")

    def add_menu_item(self):
        dialog = tk.Toplevel(self)
        dialog.title("Novo Item")
        dialog.geometry("300x180")
        dialog.transient(self)
        dialog.grab_set()

        ttk.Label(dialog, text="Nome do produto:").pack(pady=(10, 2))
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.pack(pady=5)

        ttk.Label(dialog, text="Preço (R$):").pack(pady=(5, 2))
        price_entry = ttk.Entry(dialog, width=15)
        price_entry.pack(pady=5)

        def save_item():
            name = name_entry.get().strip()
            price_str = price_entry.get().replace(",", ".")
            if not name:
                messagebox.showwarning("Atenção", "O nome não pode estar vazio.", parent=dialog)
                return
            try:
                price = float(price_str)
                if price < 0: raise ValueError
                self.menu.append((name, price))
                self.refresh_menu_listbox()
                self.save_state() # <- Salva ao criar item
                dialog.destroy()
            except ValueError:
                messagebox.showwarning("Atenção", "Insira um preço numérico válido.", parent=dialog)

        ttk.Button(dialog, text="Adicionar", command=save_item).pack(pady=10)

    def edit_menu_item(self):
        sel = self.menu_listbox.curselection()
        if not sel: return
        idx = sel[0]
        old_name, old_price = self.menu[idx]

        dialog = tk.Toplevel(self)
        dialog.title("Editar Preço")
        dialog.geometry("300x140")
        dialog.transient(self)
        dialog.grab_set()

        ttk.Label(dialog, text=f"Novo preço para: {old_name}").pack(pady=(10, 5))
        price_entry = ttk.Entry(dialog, width=15)
        price_entry.insert(0, str(old_price))
        price_entry.pack(pady=5)

        def save_edit():
            price_str = price_entry.get().replace(",", ".")
            try:
                new_price = float(price_str)
                if new_price < 0: raise ValueError
                self.menu[idx] = (old_name, new_price)
                self.refresh_menu_listbox()
                self.selected_label.config(text=f"Selecionado: {old_name} — {format_currency(new_price)}")
                self.save_state() # <- Salva ao editar item
                dialog.destroy()
            except ValueError:
                messagebox.showwarning("Atenção", "Insira um preço numérico válido.", parent=dialog)

        ttk.Button(dialog, text="Salvar", command=save_edit).pack(pady=10)

    def delete_menu_item(self):
        sel = self.menu_listbox.curselection()
        if not sel: return
        idx = sel[0]
        name, _ = self.menu[idx]
        if messagebox.askyesno("Confirmar Exclusão", f"Excluir '{name}' do cardápio?"):
            self.menu.pop(idx)
            self.refresh_menu_listbox()
            self.save_state() # <- Salva ao deletar item

    # ================= GESTÃO DE MESAS =================
    def create_table(self, nome=None):
        new_id = len(self.mesas) + 1
        mesa = Mesa(new_id, nome)
        self.mesas.append(mesa)
        btn = ttk.Button(self.mesas_buttons_frame, text=mesa.label_text(), style="Mesa.TButton", command=lambda m=mesa: self.select_table(m.id))
        btn.grid(row=0, column=new_id-1, padx=4, pady=4)
        self.mesa_buttons[mesa.id] = btn 
        return mesa

    def create_table_from_entry(self):
        nome = self.client_entry.get().strip()
        mesa = self.create_table(nome if nome else None)
        if nome:
            mesa.set_name(nome)
            self.mesa_buttons[mesa.id].config(text=mesa.label_text())
            messagebox.showinfo("Mesa criada", f"Mesa {mesa.id} criada com nome '{nome}'.")
            self.client_entry.delete(0, tk.END)
        self.select_table(mesa.id)
        self.save_state() # <- Salva nova mesa

    def select_table(self, mesa_id):
        idx = mesa_id - 1
        if idx < 0 or idx >= len(self.mesas): return
        mesa = self.mesas[idx]
        self.selected_table = mesa
        
        for m_id, btn in self.mesa_buttons.items():
            try: btn.config(style="Mesa.TButton")
            except Exception: pass
        try:
            self.mesa_buttons[mesa.id].config(style="SelectedMesa.TButton")
        except Exception:
            self.mesa_buttons[mesa.id].config(relief="sunken")
        
        self.client_entry.delete(0, tk.END)
        if mesa.nome:
            self.client_entry.insert(0, mesa.nome)
        self.update_table_total_label()

    def assign_name_to_selected(self):
        if not self.selected_table: return
        nome = self.client_entry.get().strip()
        if not nome: return
        self.selected_table.set_name(nome)
        self.mesa_buttons[self.selected_table.id].config(text=self.selected_table.label_text())
        self.update_table_total_label()
        self.save_state() # <- Salva ao renomear mesa

    def clear_selected_name(self):
        if not self.selected_table or not self.selected_table.nome: return
        if messagebox.askyesno("Confirmar", f"Remover o nome '{self.selected_table.nome}' da Mesa {self.selected_table.id}?"):
            self.selected_table.clear_name()
            self.mesa_buttons[self.selected_table.id].config(text=self.selected_table.label_text())
            self.client_entry.delete(0, tk.END)
            self.save_state()

    def clear_selected_sales(self):
        if not self.selected_table or not self.selected_table.vendas: return
        if messagebox.askyesno("Confirmar", f"Limpar todas as vendas da Mesa {self.selected_table.id}?"):
            idx = self.selected_table.id - 1
            self.history = [h for h in self.history if h.get("table_id") != idx]
            self.selected_table.clear_sales()
            self.refresh_history_listbox()
            self.total = sum(e["price"] for e in self.history)
            self.update_total_label()
            self.update_table_total_label()
            self.save_state()

    # ================= VENDAS E HISTÓRICO =================
    def include_sold(self):
        sel = self.menu_listbox.curselection()
        if not sel: return
        if not self.selected_table: return
        
        index = sel[0]
        name, price = self.menu[index]
        
        entry = self.selected_table.add_sale(name, price)
        
        self.history.append(entry)
        self.total += price
        self.history_listbox.insert(tk.END, f"{entry['time']} — {entry['name']} — {format_currency(entry['price'])} — {entry['table_label']}")
        self.update_total_label()
        self.update_table_total_label()
        self.save_state() # <- Salva a venda!

    def delete_selected_sale(self):
        sel = self.history_listbox.curselection()
        if not sel: return
            
        idx = sel[0]
        venda_para_excluir = self.history[idx]
        
        if not messagebox.askyesno("Confirmar", f"Deseja realmente excluir a venda '{venda_para_excluir['name']}' da {venda_para_excluir['table_label']}?"):
            return

        self.history.pop(idx)
        self.total -= venda_para_excluir["price"]
        
        mesa = self.mesas[venda_para_excluir["table_id"]]
        mesa.remove_sale(venda_para_excluir["id"])
        
        self.refresh_history_listbox()
        self.update_total_label()
        self.update_table_total_label()
        self.save_state() # <- Salva após exclusão!

    def refresh_history_listbox(self):
        self.history_listbox.delete(0, tk.END)
        for e in self.history:
            self.history_listbox.insert(tk.END, f"{e['time']} — {e['name']} — {format_currency(e['price'])} — {e['table_label']}")

    def update_total_label(self):
        self.total_label.config(text=f"Total Geral: {format_currency(self.total)}")

    def update_table_total_label(self):
        if not self.selected_table:
            self.table_total_label.config(text="Total Mesa: R$ 0,00")
            return
        label = f"Total Mesa {self.selected_table.id}: {format_currency(self.selected_table.total)}"
        if self.selected_table.nome:
            label = f"Total Mesa {self.selected_table.id} ({self.selected_table.nome}): {format_currency(self.selected_table.total)}"
        self.table_total_label.config(text=label)

    def export_txt(self):
        # Código de exportação permanece igual, omitido por brevidade
        pass