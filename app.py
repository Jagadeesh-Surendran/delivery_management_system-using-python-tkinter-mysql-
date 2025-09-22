import tkinter as tk
from tkinter import ttk, messagebox
import database as db

class DeliveryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Delivery Management System")
        self.root.geometry("1100x700")

        self.selected_item_id = None
        self.sort_column = "ID"
        self.sort_reverse = False

        # --- Main Frames ---
        top_frame = tk.Frame(root, pady=10)
        top_frame.pack(fill="x")
        
        self.stats_frame = tk.Frame(root, pady=5)
        self.stats_frame.pack(fill="x")

        controls_frame = tk.Frame(root, padx=10, pady=10)
        controls_frame.pack(fill="x")

        tree_frame = tk.Frame(root, padx=10, pady=10)
        tree_frame.pack(fill="both", expand=True)
        
        # --- Statistics Display ---
        self.stats_label = tk.Label(self.stats_frame, text="Loading stats...", font=("Arial", 12, "italic"))
        self.stats_label.pack()

        # --- Search Bar ---
        tk.Label(top_frame, text="Search:", font=("Arial", 12)).pack(side="left", padx=(10,5))
        self.search_entry = tk.Entry(top_frame, font=("Arial", 12), width=40)
        self.search_entry.pack(side="left", padx=5)
        tk.Button(top_frame, text="Search", command=self.search_items).pack(side="left", padx=5)
        tk.Button(top_frame, text="Show All", command=self.populate_list).pack(side="left", padx=5)

        # --- Input Fields & Labels ---
        tk.Label(controls_frame, text="Customer:", font=("Arial", 12)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.customer_entry = tk.Entry(controls_frame, font=("Arial", 12), width=30)
        self.customer_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(controls_frame, text="Address:", font=("Arial", 12)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.address_entry = tk.Entry(controls_frame, font=("Arial", 12), width=30)
        self.address_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(controls_frame, text="Item:", font=("Arial", 12)).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.item_entry = tk.Entry(controls_frame, font=("Arial", 12), width=30)
        self.item_entry.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(controls_frame, text="Status:", font=("Arial", 12)).grid(row=1, column=2, padx=5, pady=5, sticky="w")
        self.status_var = tk.StringVar()
        self.status_options = ttk.Combobox(controls_frame, textvariable=self.status_var, font=("Arial", 12), width=28, state="readonly")
        self.status_options['values'] = ('Pending', 'Out for Delivery', 'Delivered', 'Cancelled')
        self.status_options.grid(row=1, column=3, padx=5, pady=5)
        self.status_options.current(0)

        # --- Buttons ---
        button_frame = tk.Frame(controls_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=10)
        tk.Button(button_frame, text="Add Delivery", command=self.add_item).pack(side="left", padx=5)
        tk.Button(button_frame, text="Update Selected", command=self.update_item).pack(side="left", padx=5)
        tk.Button(button_frame, text="Delete Selected", command=self.delete_item).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clear Fields", command=self.clear_fields).pack(side="left", padx=5)

        # --- Treeview Display ---
        columns = ("ID", "Customer", "Address", "Item", "Status", "Created", "Updated")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col, command=lambda _col=col: self.sort_column(_col, False))
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Customer", width=150)
        self.tree.column("Address", width=200)
        self.tree.column("Item", width=150)
        self.tree.column("Status", width=120, anchor="center")
        self.tree.column("Created", width=150)
        self.tree.column("Updated", width=150)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)
        self.populate_list()

    def populate_list(self, data=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        rows = data if data is not None else db.view_deliveries()
        for row in rows:
            self.tree.insert("", "end", values=row)
        self.update_stats()
        self.clear_fields()

    def update_stats(self):
        counts = db.get_status_counts()
        stats_text = " | ".join([f"{item['status']}: {item['count']}" for item in counts])
        self.stats_label.config(text=f"Current Stats: {stats_text}")

    def add_item(self):
        if not all([self.customer_entry.get(), self.address_entry.get(), self.item_entry.get()]):
            messagebox.showerror("Validation Error", "Customer, Address, and Item fields are required.")
            return
        
        db.add_delivery(self.customer_entry.get(), self.address_entry.get(), self.item_entry.get(), self.status_var.get())
        self.populate_list()
        messagebox.showinfo("Success", "Delivery added successfully.")

    def on_item_select(self, event):
        try:
            selected_items = self.tree.selection()
            if not selected_items: return
            
            item_data = self.tree.item(selected_items[0], "values")
            self.selected_item_id = item_data[0]
            
            self.clear_fields(keep_selection=True)
            self.customer_entry.insert(0, item_data[1])
            self.address_entry.insert(0, item_data[2])
            self.item_entry.insert(0, item_data[3])
            self.status_var.set(item_data[4])
        except IndexError:
            pass

    def update_item(self):
        if self.selected_item_id is None:
            messagebox.showerror("Selection Error", "No delivery selected to update.")
            return
        
        db.update_delivery(self.selected_item_id, self.customer_entry.get(), self.address_entry.get(), self.item_entry.get(), self.status_var.get())
        self.populate_list()
        messagebox.showinfo("Success", "Delivery updated successfully.")

    def delete_item(self):
        if self.selected_item_id is None:
            messagebox.showerror("Selection Error", "No delivery selected to delete.")
            return

        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this delivery?"):
            db.delete_delivery(self.selected_item_id)
            self.populate_list()
            messagebox.showinfo("Success", "Delivery deleted successfully.")

    def clear_fields(self, keep_selection=False):
        self.customer_entry.delete(0, tk.END)
        self.address_entry.delete(0, tk.END)
        self.item_entry.delete(0, tk.END)
        self.status_var.set('Pending')
        if not keep_selection:
            self.selected_item_id = None
            if self.tree.selection():
                self.tree.selection_remove(self.tree.selection()[0])

    def search_items(self):
        query = self.search_entry.get()
        if not query:
            self.populate_list()
            return
        
        search_results = db.search_deliveries(query)
        if not search_results:
            messagebox.showinfo("No Results", "No deliveries found matching your search.")
        self.populate_list(data=search_results)

    def sort_column(self, col, reverse):
        # Get data from treeview
        data = [(self.tree.set(child, col), child) for child in self.tree.get_children('')]
        
        # Sort data
        data.sort(reverse=reverse)
        
        for index, (val, child) in enumerate(data):
            self.tree.move(child, '', index)
            
        # Toggle reverse sort for next click
        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))


if __name__ == "__main__":
    root = tk.Tk()
    app = DeliveryApp(root)
    root.mainloop()