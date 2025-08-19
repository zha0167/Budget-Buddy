#Johnny Zhang
#Date: 15/8/2025
#description: Personal Budget Tracker App 


#for UI
from tkinter import *
from tkinter import messagebox

import csv
import json
import os

#modules for graph feature, setting budget
from datetime import datetime
import matplotlib.pyplot as plt
from tkcalendar import Calendar


#.json file to store budget settings (start/end date, amount) which is naturally represented in .json file
BUDGET_FILE = r"C:\Users\ZHA0167\OneDrive - Melbourne High School\2025\Computing\budget.json"

#csv file simpliefies multiple headers (Type, Amount, Category, Date, Note) for each transaction (row)
DATA_FILE = r"C:\Users\ZHA0167\OneDrive - Melbourne High School\2025\Computing\transactions.csv"
CATEGORIES = ["Food", "Transport", "Entertainment", "Shopping", "Bills", "Other"]

print("Budget file path:", os.path.abspath(BUDGET_FILE))

class BudgetApp: #class for the entire app
    def __init__(self, root):
        self.root = root
        self.root.title("Budget Buddy")
        self.root.geometry("1000x700")
        self.root.configure(bg="#f0f4f7")

        self.frames = {}
        #for loop to create instances of each page
        for Page in (HomePage, TransactionPage, GraphPage):
            frame = Page(parent=self.root, controller=self) #controller allows different pages to 'talk' to each other so you can switch between them
            self.frames[Page.__name__] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame("HomePage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

 #selection sort function for all inputs with the choice of searching by different categories       
def selection_sort(data, key_fn, reverse=False): #key_fn = 
    n = len(data)
    for i in range(n): #loops through each index in array of inputs
        min_idx = i
        for j in range(i + 1, n): #compares value at current index to each other index and swaps them depending on sort condition defined by dropdown menu
            if (not reverse and key_fn(data[j]) < key_fn(data[min_idx])) or \
            (reverse and key_fn(data[j]) > key_fn(data[min_idx])):
                min_idx = j
        data[i], data[min_idx] = data[min_idx], data[i] #swaps 2 values if one is smaller than the other
    return data

class HomePage(Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f0f4f7")
        self.controller = controller

        Label(self, text="Dashboard", font=("Arial", 20, "bold"), bg="#f0f4f7").pack(pady=10)
        frame_main = Frame(self, bg="#f0f4f7")
        frame_main.pack(pady=10)

        # Column 1: Total Balance and Recent Transactions
        col1 = Frame(frame_main, bg="#e0e7ef", width=300, height=500, bd=2, relief=GROOVE)
        col1.grid(row=0, column=0, padx=10)
        col1.pack_propagate(False) #keeps size of column constant

        Label(col1, text="Total Balance", font=("Arial", 14, "bold"), bg="#e0e7ef").pack(pady=10)
        self.balance_label = Label(col1, text="$0.00", font=("Arial", 16), bg="#e0e7ef")
        self.balance_label.pack()

        Label(col1, text="Recent Transactions", font=("Arial", 12, "bold"), bg="#e0e7ef").pack(pady=10)
        self.tx_listbox = Listbox(col1, height=15, width=40)
        self.tx_listbox.pack()
        # details label to show full note/details of selected transaction
        self.detail_label = Label(col1, text="", font=("Arial", 10), bg="#e0e7ef", wraplength=260, justify=LEFT)
        self.detail_label.pack(pady=6)
        # bind selection event
        self.tx_listbox.bind("<<ListboxSelect>>", self.show_selected_details)

        Button(col1, text="Delete Selected", bg="red", fg="white", command=self.delete_selected).pack(side = LEFT, pady=0, padx=5)

        # Dropdown for sort options
        self.sort_option = StringVar(value="Sort By")
        sort_menu = OptionMenu(col1, self.sort_option,
        "Price (Low → High)",
        "Price (High → Low)",
        "Alphabetical (A → Z)",
        "Date (Oldest → Newest)",
        "Date (Newest → Oldest)"  )

        sort_menu.pack(pady=5, side=LEFT)

        
        # Button to apply sort
        Button(col1, text="Sort", bg="#607d8b", fg="white", command=self.apply_sort, width=5).pack(pady=5, side=LEFT, padx=5)

        # Column 2: Add Transactions
        col2 = Frame(frame_main, bg="#e0e7ef", width=300, height=500, bd=2, relief=GROOVE)
        col2.grid(row=0, column=1, padx=10)
        col2.pack_propagate(False)

        Label(col2, text="Transactions", font=("Arial", 14, "bold"), bg="#e0e7ef").pack(pady=20)
        Button(col2, text="Add Income", width=20, bg="#4caf50", fg="white",
               command=lambda: self.open_tx_page("Income")).pack(pady=10)
        Button(col2, text="Add Expense", width=20, bg="#f44336", fg="white",
               command=lambda: self.open_tx_page("Expense")).pack(pady=10)

        # Column 3: Budget and Graphs
        col3 = Frame(frame_main, bg="#e0e7ef", width=300, height=500, bd=2, relief=GROOVE)
        col3.grid(row=0, column=2, padx=10)
        col3.pack_propagate(False)

        Label(col3, text="Settings", font=("Arial", 14, "bold"), bg="#e0e7ef").pack(pady=20)
        Button(col3, text="Set Weekly Budget", width=20, bg="#3f51b5", fg="white",
            command=self.set_weekly_budget).pack(pady=10)

        self.budget_label = Label(col3, text="", font=("Arial", 12), bg="#e0e7ef", wraplength=280, justify=LEFT)
        self.budget_label.pack(pady=5)

        self.show_budget()
        
        #Search bar
        search_frame = Frame(self, bg="#f0f4f7")
        search_frame.pack(pady=15)

        Label(search_frame, text="Search by:", bg="#f0f4f7").pack(side=LEFT, padx=6)

        self.search_option = StringVar(value="Category")
        OptionMenu(search_frame, self.search_option, "Category", "Note").pack(side=LEFT, padx=6)

        self.search_var = StringVar()
        Entry(search_frame, textvariable=self.search_var, width=30).pack(side=LEFT, padx=6)

        Button(search_frame, text="Go", bg="#2196f3", fg="white",
            command=self.search_transactions).pack(padx=6)

        self.refresh_dashboard()

        Button(col3, text="View Graphs", width=20, bg="#ff9800", fg="white",
       command=lambda: controller.show_frame("GraphPage")).pack(side=BOTTOM, pady=20)

    def refresh_dashboard(self):
        #check if today's date = end date for budget if one is set
        #existence check
        if os.path.exists(BUDGET_FILE):
            with open(BUDGET_FILE, "r") as f:
                budget_data = json.load(f)

            end_dt = datetime.strptime(budget_data["end_date"], "%d/%m/%Y")
            start_dt = datetime.strptime(budget_data["start_date"], "%d/%m/%Y")
            today = datetime.today()

            if today > end_dt:
                # Calculate expenses in budget period
                total_expense = 0
                if os.path.exists(DATA_FILE):
                    with open(DATA_FILE, newline="") as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            row_date = datetime.strptime(row["Date"], "%d/%m/%Y")
                            if (row["Type"] == "Expense" and
                                start_dt <= row_date <= end_dt):
                                total_expense += float(row["Amount"])

                # Compare with budget
                budget_amount = budget_data["amount"]
                if total_expense <= budget_amount:
                    message = f"Budget period ended.\nYou stayed within budget!\nSpent: ${total_expense:.2f} / ${budget_amount:.2f}"
                else:
                    message = f"Budget period ended.\nYou went over budget.\nSpent: ${total_expense:.2f} / ${budget_amount:.2f}"

                messagebox.showinfo("Budget Summary", message)

                #Clear budget after notifying
                os.remove(BUDGET_FILE)
                
        # make sure totals start from zero
        income = 0.00
        expense = 0.00

        # clear listbox and reset the current_rows list that maps listbox indices -> CSV rows
        #allows selection sort to sort through this later in code
        self.tx_listbox.delete(0, END)
        self.current_rows = []

        #existence check
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, newline="") as f:
                reader = list(csv.DictReader(f))  # full list of dict rows

                for row in reader:
                    # keep mapping so selection -> row works reliably
                    self.current_rows.append(row)

                    # prepare a short note display
                    note = (row.get("Note") or "").strip()
                    if note == "":
                        note_display = "-"
                    else:
                        note_display = (note[:25] + "...") if len(note) > 25 else note

                    # show category and note snippet in the listbox entry
                    self.tx_listbox.insert(
                        END,
                        f"{row.get('Date','')} - {row.get('Type','')} - {row.get('Category','')} - ${row.get('Amount','')} - {note_display}"
                    )

                    # safely accumulate totals
                    try:
                        amt = float(row.get("Amount", 0) or 0)
                    except ValueError:
                        amt = 0.0

                    if row.get("Type", "").lower() == "income":
                        income += amt
                    elif row.get("Type", "").lower() == "expense":
                        expense += amt

        total = income - expense
        self.balance_label.config(text=f"${total:.2f}")

    def open_tx_page(self, preset_type):
        self.controller.show_frame("TransactionPage")
        tx_page = self.controller.frames["TransactionPage"]
        tx_page.type_var.set(preset_type)
    
    def show_selected_details(self, event):
        # get selected index
        sel = self.tx_listbox.curselection()
        if not sel:
            self.detail_label.config(text="")
            return
        idx = sel[0]

        # ensure we have current_rows available
        if not hasattr(self, "current_rows") or idx >= len(self.current_rows):
            self.detail_label.config(text="No details available")
            return

        row = self.current_rows[idx]
        note = (row.get("Note") or "").strip()
        # build a small details string
        details = f"Date: {row.get('Date','')}\nType: {row.get('Type','')}\nCategory: {row.get('Category','')}\nAmount: ${row.get('Amount','')}\nNote: {note if note else '-'}"
        self.detail_label.config(text=details)

    def show_selected_details(self, event): #shows more detailed view of transaction if it is clicked on
        sel = self.tx_listbox.curselection()
        if not sel:
            self.detail_label.config(text="")
            return
        idx = sel[0]
        if not hasattr(self, "current_rows") or idx >= len(self.current_rows):
            self.detail_label.config(text="No details available")
            return

        row = self.current_rows[idx]
        note = (row.get("Note") or "").strip()
        details = (
            f"Date: {row.get('Date','')}\n"
            f"Type: {row.get('Type','')}\n"
            f"Category: {row.get('Category','')}\n"
            f"Amount: ${row.get('Amount','')}\n"
            f"Note: {note if note else '-'}"
        )
        self.detail_label.config(text=details)

    def delete_selected(self):
        selected = self.tx_listbox.curselection() #returns index of cursor selection
        if not selected:
            messagebox.showwarning("No selection", "Please select a transaction to delete.")
            return

        index = selected[0]
        if index >= len(self.current_rows):
            messagebox.showerror("Error", "Selected transaction does not exist.")
            return

        confirm = messagebox.askyesno("Confirm", "Delete this transaction?")
        if not confirm:
            return

        # Reload from file to ensure accurate deletion
        with open(DATA_FILE, newline="") as f:
            reader = list(csv.DictReader(f))

        if index < len(reader):
            del reader[index]

        with open(DATA_FILE, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["Type", "Amount", "Category", "Date", "Note"])
            writer.writeheader()
            writer.writerows(reader)

        messagebox.showinfo("Deleted", "Transaction successfully deleted.")
        self.refresh_dashboard()


    def apply_sort(self):
        if not os.path.exists(DATA_FILE):
            messagebox.showerror("Error", "No data file found.")
            return

        with open(DATA_FILE, newline="") as f:
            reader = list(csv.DictReader(f))
            data = list(reader)

        option = self.sort_option.get()

        if option == "Price (Low → High)": #determines how to sort
            data = selection_sort(data, key_fn=lambda x: float(x.get("Amount", 0) or 0), reverse=False)
        elif option == "Price (High → Low)":
            data = selection_sort(data, key_fn=lambda x: float(x.get("Amount", 0) or 0), reverse=True)
        elif option == "Alphabetical (A → Z)":
            data = selection_sort(data, key_fn=lambda x: (x.get("Category") or "").lower(), reverse=False)
        elif option == "Date (Oldest → Newest)":
            data = selection_sort(data, key_fn=lambda x: datetime.strptime(x.get("Date", "01/01/1900"), "%d/%m/%Y"), reverse=False)
        elif option == "Date (Newest → Oldest)":
            data = selection_sort(data, key_fn=lambda x: datetime.strptime(x.get("Date", "01/01/1900"), "%d/%m/%Y"), reverse=True)
        else:
            messagebox.showwarning("Sort Option", "Please select a valid sort option.")
            return

        # update the mapping to the currently displayed rows
        self.current_rows = data

        # repopulate listbox and recompute totals for the sorted view
        self.tx_listbox.delete(0, END)
        income = 0.00
        expense = 0.00
        for row in data:
            note = (row.get("Note") or "").strip()
            if note == "":
                note_display = "-"
            else:
                note_display = (note[:25] + "...") if len(note) > 25 else note

            self.tx_listbox.insert(
                END,
                f"{row.get('Date','')} - {row.get('Type','')} - {row.get('Category','')} - ${row.get('Amount','')} - {note_display}"
            )

            try:
                amt = float(row.get("Amount", 0) or 0)
            except ValueError:
                amt = 0.00

            if row.get("Type", "").lower() == "income":
                income += amt
            elif row.get("Type", "").lower() == "expense":
                expense += amt

        total = income - expense
        self.balance_label.config(text=f"${total:.2f}")

        messagebox.showinfo("Sorted", f"Transactions sorted by: {option}")

    def search_transactions(self):
        keyword = self.search_var.get().lower()
        if not keyword:
            messagebox.showwarning("Search", "Please enter a search term.")
            return

        self.tx_listbox.selection_clear(0, END)
        found = False

        # Linear search through listbox items
        for idx in range(self.tx_listbox.size()):
            item_text = self.tx_listbox.get(idx).lower()
            if keyword in item_text:
                self.tx_listbox.selection_set(idx)
                found = True

        if not found:
            messagebox.showinfo("Search", "No matching transactions found.")
    
    def set_weekly_budget(self):
        popup = Toplevel(self)
        popup.title("Set Weekly Budget")
        popup.geometry("300x600")

        Label(popup, text="Select Start Date:", font=("Arial", 12)).pack(pady=5)
        cal_start = Calendar(popup, date_pattern="dd/mm/yyyy")
        cal_start.pack(pady=5)

        Label(popup, text="Select End Date:", font=("Arial", 12)).pack(pady=5)
        cal_end = Calendar(popup, date_pattern="dd/mm/yyyy")
        cal_end.pack(pady=5)

        Label(popup, text="Enter Budget Amount ($):", font=("Arial", 12)).pack(pady=5)
        budget_var = StringVar()
        Entry(popup, textvariable=budget_var).pack(pady=5)

        def save_budget():
            try:
                budget_amount = float(budget_var.get())
                start_date = cal_start.get_date()
                end_date = cal_end.get_date()

                # Check if exactly 7 days apart
                start_dt = datetime.strptime(start_date, "%d/%m/%Y")
                end_dt = datetime.strptime(end_date, "%d/%m/%Y")
                if (end_dt - start_dt).days != 7:
                    messagebox.showerror("Error", "Start and end dates must be exactly 7 days apart.")
                    return

                budget_data = {
                    "start_date": start_date,
                    "end_date": end_date,
                    "amount": budget_amount
                }
                with open(BUDGET_FILE, "w") as f:
                    json.dump(budget_data, f)

                self.show_budget()
                popup.destroy()
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid number for budget.")

        Button(popup, text="Save", command=save_budget, bg="green", fg="white").pack(pady=10)

    def show_budget(self):
        if os.path.exists(BUDGET_FILE):
            with open(BUDGET_FILE, "r") as f:
                budget_data = json.load(f)
            budget_text = f"Budget: ${budget_data['amount']:.2f}\n({budget_data['start_date']} to {budget_data['end_date']})"
        else:
            budget_text = "No weekly budget set"
        self.budget_label.config(text=budget_text)

        # Add clear button below budget label
        def clear_budget():
            if os.path.exists(BUDGET_FILE):
                os.remove(BUDGET_FILE) #remove from .json file
            self.budget_label.config(text="No weekly budget set")

        clear_btn = Button(self.budget_label.master, text="Clear Budget", command=clear_budget, bg="red", fg="white")
        clear_btn.pack(pady=5)

class TransactionPage(Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#ffffff")
        self.controller = controller

        Button(self, text="← Home", command=lambda: controller.show_frame("HomePage")).place(x=10, y=10) #button to return to main dashboard
        Label(self, text="Add Transaction", font=("Arial", 18, "bold"), bg="#ffffff").pack(pady=20)

        form = Frame(self, bg="#ffffff")
        form.pack(pady=10)

        Label(form, text="Type:", bg="#ffffff").grid(row=0, column=0, sticky=E, padx=10, pady=5)
        self.type_var = StringVar(value="Income")   

        # Dropdowns for Type and Category
        self.type_var = StringVar(value="Income")
        self.category_var = StringVar(value=CATEGORIES[0])

        category_menu = OptionMenu(form, self.category_var, *CATEGORIES)
        category_menu.grid(row=0, column=3, padx=5)

        Label(form, text="Amount:", bg="#ffffff").grid(row=1, column=0, sticky=E, padx=10, pady=5)
        self.amount_entry = Entry(form)
        self.amount_entry.grid(row=1, column=1)

    # Function to disable category if "Income" is selected
        def update_category_state(*args):
            if self.type_var.get() == "Income":
                category_menu.config(state="disabled")
            else:
                category_menu.config(state="normal")

    # Attach the trace to monitor changes to type_var
        self.type_var.trace_add("write", update_category_state)

    # OptionMenu for type (Income/Expense)
        OptionMenu(form, self.type_var, "Income", "Expense").grid(row=0, column=1, padx=5)

    # Force initial state
        update_category_state()

        Label(form, text="Date (DD/MM/YYYY):", bg="#ffffff").grid(row=3, column=0, sticky=E, padx=10, pady=5)
        self.date_entry = Entry(form)
        self.date_entry.grid(row=3, column=1)

        Label(form, text="Note:", bg="#ffffff").grid(row=4, column=0, sticky=E, padx=10, pady=5)
        self.note_entry = Entry(form)
        self.note_entry.grid(row=4, column=1)

        Button(form, text="Submit", bg="#4caf50", fg="white", command=self.add_transaction).grid(row=5, columnspan=2, pady=10)


    def add_transaction(self):
        try:
            amount = round(float(self.amount_entry.get()), 2)

            #range check for amount
            if amount <= 0:
                messagebox.showerror('Error', 'Please enter a positive amount.')
                self.amount_entry.delete(0, END)  # clear invalid input
                self.date_entry.delete(0,END) # clear date as well
                return
            
            category = self.category_var.get()
            date = self.date_entry.get()
            note = self.note_entry.get()
            t_type = self.type_var.get()

            datetime.strptime(date, "%d/%m/%Y")  # validate date format

            file_empty = not os.path.exists(DATA_FILE) or os.stat(DATA_FILE).st_size == 0

            with open(DATA_FILE, "a", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["Type", "Amount", "Category", "Date", "Note"])
                if file_empty:
                    writer.writeheader()
                writer.writerow({
                    "Type": t_type,
                    "Amount": amount,
                    "Category": category,
                    "Date": date,
                    "Note": note
                })

            messagebox.showinfo("Success", "Transaction recorded.")
            self.clear_entries()
            self.controller.frames["HomePage"].refresh_dashboard()
        except Exception as e:
            messagebox.showerror("Error", f"Invalid input: {e}")

    def clear_entries(self):
        self.amount_entry.delete(0, END)
        self.date_entry.delete(0, END)
        self.note_entry.delete(0, END)
        self.category_var.set(CATEGORIES[0])
        self.type_var.set("Income")

class GraphPage(Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg="#f0f4f7")
        self.controller = controller

        Button(self, text="← Home", command=lambda: controller.show_frame("HomePage")).place(x=10, y=10)
        Label(self, text="Spending Graphs", font=("Arial", 18, "bold"), bg="#f0f4f7").pack(pady=20)

        Button(self, text="Pie Chart", width=20, command=self.show_pie).pack(pady=10)
        Button(self, text="Bar Chart", width=20, command=self.show_bar).pack(pady=10)

    def show_pie(self):
        data = {} #dictionary for data from csv to a key-value format for processing into graphs
        income_total = 0

        with open(DATA_FILE, newline="") as f: #opens transactions.csv to read income and expense transactions
            reader = csv.DictReader(f)
            for row in reader:
                amt = float(row["Amount"])
                if row["Type"] == "Income":
                    income_total += amt
                elif row["Type"] == "Expense":
                    cat = row["Category"]
                    data[cat] = data.get(cat, 0) + amt

        if income_total == 0 and not data: #existence check for data
            messagebox.showinfo("Info", "No transactions recorded.")
            return

        if income_total > 0:
            data["Income"] = income_total  # Add income as its own slice in pie chart

        plt.figure(figsize=(6, 6))
        plt.pie(data.values(), labels=data.keys(), autopct="%1.1f%%")
        plt.title("Income and Expense Distribution")
        plt.show()


    def show_bar(self):
        totals_income = 0
        totals_expense_by_cat = {}

        with open(DATA_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                amt = float(row["Amount"])
                if row["Type"] == "Income": #type checking
                    totals_income += amt
                elif row["Type"] == "Expense":
                    cat = row["Category"]
                    totals_expense_by_cat[cat] = totals_expense_by_cat.get(cat, 0) + amt #converts amount and type/category from csv file to dictionary

        if totals_income == 0 and not totals_expense_by_cat: #existence check for data in newly created dictionary
            messagebox.showinfo("Info", "No transactions recorded.")
            return

        # Categories for stacking (order them to be consistent)
        categories = list(totals_expense_by_cat.keys())
        expense_values = [totals_expense_by_cat[cat] for cat in categories]

        import numpy as np
        fig, ax = plt.subplots()

        x_positions = np.arange(2)  # 0 = Income, 1 = Expenses

        # Income bar
        ax.bar(x_positions[0], totals_income, color="green", label="Income")

        # Expenses stacked bar
        bottom = 0 #starting position for first category
        for cat, val in zip(categories, expense_values):
            ax.bar(x_positions[1], val, bottom=bottom, label=cat)
            bottom += val #changes starting position for next category to be on top of first

        #layout of graph
        ax.set_xticks(x_positions)
        ax.set_xticklabels(["Income", "Expenses"])
        ax.set_ylabel("Amount")
        ax.set_title("Income vs Expenses (stacked by category)")
        ax.legend()

        plt.tight_layout()
        plt.show()


    def aggregate_expenses(self): #sums up total amount of expenses in a dictionary
        totals = {}
        with open(DATA_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["Type"] == "Expense":
                    cat = row["Category"]
                    amt = float(row["Amount"])
                    totals[cat] = totals.get(cat, 0) + amt
        return totals

if __name__ == "__main__":
    root = Tk()
    app = BudgetApp(root)
    root.mainloop()
