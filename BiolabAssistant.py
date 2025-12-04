import tkinter as tk
from tkinter import messagebox, ttk
from collections import deque

# Logika BioLab
class BioLabAssistant:
    def __init__(self):
        self.samples = []
        self.undo_stack = deque()
        self.task_queue = deque()

    def add_sample(self, name, concentration):
        if concentration > 0:
            sample = {"name": name, "concentration": concentration}
            self.samples.append(sample)
            self.undo_stack.append(("add", sample))
            return True
        return False

    def remove_sample_by_name(self, name):
        for s in self.samples:
            if s["name"] == name:
                self.samples.remove(s)
                self.undo_stack.append(("remove", s))
                return s
        return None

    def undo(self):
        if self.undo_stack:
            action, data = self.undo_stack.pop()
            if action == "add":
                self.samples.remove(data)
            elif action == "remove":
                self.samples.append(data)
            return True
        return False

    def add_task(self, task):
        self.task_queue.append(task)

    def process_task(self):
        if self.task_queue:
            return self.task_queue.popleft()
        return None

    def calculate_average_concentration(self):
        if not self.samples:
            return 0
        total = sum(s["concentration"] for s in self.samples)
        return total / len(self.samples)


class AdvancedBioLabAssistant(BioLabAssistant):
    def __init__(self):
        super().__init__()
        self.experiments = []

        # Data awal
        self.add_sample("DNA Sample 1", 5.2)
        self.add_sample("Protein Sample 1", 3.8)
        self.add_sample("Cell Culture 1", 7.1)

        self.add_task("Analyze DNA sequence")
        self.add_task("Prepare protein buffer")
        self.add_task("Check cell viability")

        self.add_experiment("PCR Experiment", "Successful amplification")
        self.add_experiment("Western Blot", "Bands detected")
        self.add_experiment("Microscopy", "Cells observed")

    def add_experiment(self, name, result):
        self.experiments.append({"name": name, "result": result})

    def calculate_average_concentration(self):
        return super().calculate_average_concentration() * 1.1

# GUI dengan STATUS
class BioLabApp:
    def __init__(self, root):
        self.assistant = AdvancedBioLabAssistant()
        self.root = root
        self.root.title("BioLab Assistant")

        tk.Label(root, text="BioLab Assistant", font=("Arial", 14, "bold")).pack()

        # INPUT SAMPLE
        self.name_entry = tk.Entry(root)
        self.name_entry.insert(0, "Sample Name")
        self.name_entry.pack()

        self.conc_entry = tk.Entry(root)
        self.conc_entry.insert(0, "Concentration")
        self.conc_entry.pack()

        tk.Button(root, text="Add Sample", command=self.add_sample).pack(pady=3)

        # DROPDOWN REMOVE SAMPLE
        tk.Label(root, text="Remove Sample:").pack()
        self.sample_dropdown = ttk.Combobox(root, values=self.get_sample_names())
        self.sample_dropdown.pack()

        tk.Button(root, text="Remove Selected Sample", command=self.remove_selected_sample).pack(pady=3)

        tk.Button(root, text="Undo", command=self.undo_action).pack(pady=3)

        tk.Button(root, text="Calculate Average", command=self.show_average).pack(pady=3)

        # TASK QUEUE
        self.task_entry = tk.Entry(root)
        self.task_entry.insert(0, "Task Description")
        self.task_entry.pack()

        tk.Button(root, text="Add Task", command=self.add_task).pack(pady=3)

        tk.Label(root, text="Next Task in Queue:").pack()
        self.task_dropdown = ttk.Combobox(root, values=list(self.assistant.task_queue))
        self.task_dropdown.pack()

        tk.Button(root, text="Process Task", command=self.process_task).pack(pady=3)

        # EXPERIMENTS
        self.exp_entry = tk.Entry(root)
        self.exp_entry.insert(0, "Experiment Name")
        self.exp_entry.pack()

        self.result_entry = tk.Entry(root)
        self.result_entry.insert(0, "Result")
        self.result_entry.pack()

        tk.Button(root, text="Add Experiment", command=self.add_experiment).pack(pady=3)

        tk.Label(root, text="Experiments:").pack()
        self.exp_dropdown = ttk.Combobox(root, values=self.get_experiment_names())
        self.exp_dropdown.pack()

        # HASIL EKSPERIMEN
        self.exp_dropdown.bind("<<ComboboxSelected>>", self.show_experiment_result)

        self.result_label = tk.Label(root, text="Result will appear here", fg="blue")
        self.result_label.pack(pady=5)

        # STATUS LABEL (BARU)
        self.status_label = tk.Label(root, text="Status: Ready", fg="green")
        self.status_label.pack(pady=10)

    # UPDATE STATUS
    def update_status(self, message):
        self.status_label.config(text=f"Status: {message}", fg="green")

    # UPDATE DROPDOWNS
    def refresh_dropdowns(self):
        self.sample_dropdown["values"] = self.get_sample_names()
        self.task_dropdown["values"] = list(self.assistant.task_queue)
        self.exp_dropdown["values"] = self.get_experiment_names()

    def get_sample_names(self):
        return [s["name"] for s in self.assistant.samples]

    def get_experiment_names(self):
        return [e["name"] for e in self.assistant.experiments]

    # BUTTON FUNCTIONS
    def add_sample(self):
        try:
            name = self.name_entry.get()
            conc = float(self.conc_entry.get())
            if self.assistant.add_sample(name, conc):
                self.update_status(f"Sample '{name}' berhasil disimpan.")
                self.refresh_dropdowns()
            else:
                messagebox.showerror("Error", "Concentration must be > 0")
        except ValueError:
            messagebox.showerror("Error", "Concentration must be numeric")

    def remove_selected_sample(self):
        name = self.sample_dropdown.get()
        removed = self.assistant.remove_sample_by_name(name)
        if removed:
            self.update_status(f"Sample '{removed['name']}' berhasil dihapus.")
            self.refresh_dropdowns()
        else:
            messagebox.showerror("Error", "Sample not found")

    def undo_action(self):
        if self.assistant.undo():
            self.update_status("Undo berhasil.")
            self.refresh_dropdowns()
        else:
            messagebox.showerror("Error", "Nothing to undo")

    def show_average(self):
        avg = self.assistant.calculate_average_concentration()
        messagebox.showinfo("Average", f"Average Concentration: {avg:.2f}")

    def add_task(self):
        task = self.task_entry.get()
        self.assistant.add_task(task)
        self.update_status(f"Tugas '{task}' berhasil disimpan.")
        self.refresh_dropdowns()

    def process_task(self):
        task = self.assistant.process_task()
        if task:
            messagebox.showinfo("Processed", f"Task: {task}")
            self.update_status(f"Tugas '{task}' sudah diproses.")
            self.refresh_dropdowns()
        else:
            messagebox.showerror("Error", "Queue empty")

    def add_experiment(self):
        name = self.exp_entry.get()
        result = self.result_entry.get()
        self.assistant.add_experiment(name, result)
        self.update_status(f"Experiment '{name}' berhasil disimpan.")
        self.refresh_dropdowns()

    def show_experiment_result(self, event):
        selected = self.exp_dropdown.get()
        for e in self.assistant.experiments:
            if e["name"] == selected:
                self.result_label.config(text=f"Result: {e['result']}")
                return


# MAIN PROGRAM
if __name__ == "__main__":
    root = tk.Tk()
    app = BioLabApp(root)
    root.mainloop()
