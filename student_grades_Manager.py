import tkinter as tk
from tkinter import ttk, messagebox
import csv, os

CSV_FILE = "students.csv"
FIELDS = ["ID", "Name", "Math", "English", "Science"]

class StudentGradesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Grades Manager")
        self.root.geometry("850x500")
        self.root.configure(bg="white")  

        self.build_ui()
        self.load_data()

# GUI Setup 
    def build_ui(self):
        title_lbl = tk.Label(self.root, text="Student Grades Manager",
                             font=("Arial", 14, "bold"),
                             bg="white", fg="black", pady=10)
        title_lbl.pack(fill="x")

        frm_input = tk.Frame(self.root, bg="white", pady=10)
        frm_input.pack(fill="x")

        self.entries = {}
        for i, field in enumerate(FIELDS):
            lbl = tk.Label(frm_input, text=field,
                           font=("Arial", 10, "bold"), bg="white", fg="black")
            lbl.grid(row=0, column=i, padx=5, pady=5)
            ent = tk.Entry(frm_input, width=12)
            ent.grid(row=1, column=i, padx=5, pady=5)
            self.entries[field] = ent

        btn_add = tk.Button(frm_input, text="Add Student", command=self.add_student)
        btn_add.grid(row=1, column=len(FIELDS), padx=10)

        frm_search = tk.Frame(self.root, bg="white", pady=5)
        frm_search.pack(fill="x")

        tk.Label(frm_search, text="Search (ID/Name):",
                 font=("Arial", 10, "bold"), bg="white", fg="black").pack(side="left")
        self.ent_search = tk.Entry(frm_search, width=20)
        self.ent_search.pack(side="left", padx=5)
        btn_search = tk.Button(frm_search, text="Search", command=self.search_student)
        btn_search.pack(side="left", padx=5)
        btn_show_all = tk.Button(frm_search, text="Show All", command=self.show_all_students)
        btn_show_all.pack(side="left", padx=5)

        frm_table = tk.Frame(self.root, bg="white")
        frm_table.pack(fill="both", expand=True, padx=10, pady=10)

        self.tree = ttk.Treeview(frm_table, columns=FIELDS, show="headings")

        for field in FIELDS:
            self.tree.heading(field, text=field)
            self.tree.column(field, width=120, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(frm_table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Stats Button
        frm_stats = tk.Frame(self.root, bg="white", pady=10)
        frm_stats.pack(fill="x")

        btn_stats = tk.Button(frm_stats, text="Show Statistics", command=self.show_statistics)
        btn_stats.pack()

# Core Features 
    def add_student(self):
        data = []
        for field in FIELDS:
            val = self.entries[field].get().strip()
            if not val:
                messagebox.showerror("Error", f"{field} cannot be empty!")
                return

            # Validate marks (0-100)
            if field in ["Math", "English", "Science"]:
                if not val.isdigit():
                    messagebox.showerror("Error", f"{field} must be a number!")
                    return
                marks = int(val)
                if marks < 0 or marks > 100:
                    messagebox.showerror("Error", f"{field} must be between 0 and 100!")
                    return
                val = str(marks)

            data.append(val)

        # Check for duplicate ID
        new_id = data[0]

        # Check in Treeview
        for item in self.tree.get_children():
            row = self.tree.item(item)["values"]
            if row[0] == new_id:
                messagebox.showerror("Error", f"ID {new_id} already exists!")
                return

        # Check in CSV file
        if os.path.isfile(CSV_FILE):
            with open(CSV_FILE, "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["ID"] == new_id:
                        messagebox.showerror("Error", f"ID {new_id} already exists in file!")
                        return

        # If unique 
        self.tree.insert("", "end", values=data)
        self.save_to_csv(data)

        for ent in self.entries.values():
            ent.delete(0, tk.END)

    def save_to_csv(self, data):
        file_exists = os.path.isfile(CSV_FILE)
        with open(CSV_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(FIELDS)
            writer.writerow(data)

    def load_data(self):
        if not os.path.isfile(CSV_FILE):
            return
        with open(CSV_FILE, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                data = [row[field] for field in FIELDS]
                self.tree.insert("", "end", values=data)

    def search_student(self):
        query = self.ent_search.get().strip().lower()
        if not query:
            messagebox.showinfo("Info", "Enter ID or Name to search.")
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        with open(CSV_FILE, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if query in row["ID"].lower() or query in row["Name"].lower():
                    data = [row[field] for field in FIELDS]
                    self.tree.insert("", "end", values=data)

    def show_all_students(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.load_data()

    def show_statistics(self):
        if not os.path.isfile(CSV_FILE):
            messagebox.showerror("Error", "No data available!")
            return

        stats = {}
        for subject in FIELDS[2:]:
            marks = []
            with open(CSV_FILE, "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        marks.append(int(row[subject]))
                    except ValueError:
                        pass
            if marks:
                stats[subject] = {
                    "Average": sum(marks) / len(marks),
                    "Highest": max(marks),
                    "Lowest": min(marks)
                }

        msg = ""
        for subject, data in stats.items():
            msg += f"{subject} → Avg: {data['Average']:.2f}, High: {data['Highest']}, Low: {data['Lowest']}\n"

        messagebox.showinfo("Statistics", msg if msg else "No statistics available.")


# Run App 
if __name__ == "__main__":
    root = tk.Tk()
    app = StudentGradesApp(root)
    root.mainloop()
