import tkinter as tk
from tkinter import ttk
import psutil

class SystemMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Системный монитор")
        self.root.geometry("500x400")
        self.root.resizable(True, True)
        
        self.running = False
        self.update_thread = None
        
        title = tk.Label(root, text="Системный монитор", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        # CPU
        frame_cpu = tk.LabelFrame(root, text="Загрузка CPU", padx=10, pady=10)
        frame_cpu.pack(fill="x", padx=10, pady=5)
        
        self.cpu_label = tk.Label(frame_cpu, text="0%", font=("Arial", 24, "bold"))
        self.cpu_label.pack()
        
        self.cpu_progress = ttk.Progressbar(frame_cpu, length=400, mode='determinate')
        self.cpu_progress.pack(pady=5)
        
        # RAM
        frame_ram = tk.LabelFrame(root, text="Оперативная память", padx=10, pady=10)
        frame_ram.pack(fill="x", padx=10, pady=5)
        
        self.ram_label = tk.Label(frame_ram, text="0% (0.00 ГБ / 0.00 ГБ)", font=("Arial", 12))
        self.ram_label.pack()
        
        self.ram_progress = ttk.Progressbar(frame_ram, length=400, mode='determinate')
        self.ram_progress.pack(pady=5)
        
        # Disk
        frame_disk = tk.LabelFrame(root, text="Загруженность диска", padx=10, pady=10)
        frame_disk.pack(fill="x", padx=10, pady=5)
        
        self.disk_label = tk.Label(frame_disk, text="0% (0.00 ГБ / 0.00 ГБ)", font=("Arial", 12))
        self.disk_label.pack()
        
        self.disk_progress = ttk.Progressbar(frame_disk, length=400, mode='determinate')
        self.disk_progress.pack(pady=5)
        
        # Кнопки
        frame_buttons = tk.Frame(root)
        frame_buttons.pack(pady=10)
        
        self.start_btn = tk.Button(frame_buttons, text="Старт", command=self.start_monitoring, bg="#19D500", fg='white', font=("Arial", 12))
        self.start_btn.pack(side="left", padx=5)
        
        self.stop_btn = tk.Button(frame_buttons, text="Стоп", command=self.stop_monitoring, bg="#980101", fg='white', font=("Arial", 12), state="disabled")
        self.stop_btn.pack(side="left", padx=5)
        
        # Статусбар
        self.status_var = tk.StringVar()
        self.status_var.set("Нажмите 'Старт' для начала мониторинга")
        status_bar = tk.Label(root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")
    
    def get_system_stats(self):
        cpu = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        return {
            'cpu': cpu,
            'ram_percent': memory.percent,
            'ram_used': memory.used / (1024**3),
            'ram_total': memory.total / (1024**3),
            'disk_percent': disk.percent,
            'disk_used': disk.used / (1024**3),
            'disk_total': disk.total / (1024**3)
        }
    
    def update_display(self):
        if not self.running:
            return
        
        stats = self.get_system_stats()
        
        self.cpu_label.config(text=f"{stats['cpu']:.1f}%")
        self.cpu_progress['value'] = stats['cpu']
        
        self.ram_label.config(text=f"{stats['ram_percent']:.1f}% ({stats['ram_used']:.2f} ГБ / {stats['ram_total']:.2f} ГБ)")
        self.ram_progress['value'] = stats['ram_percent']
        
        self.disk_label.config(text=f"{stats['disk_percent']:.1f}% ({stats['disk_used']:.2f} ГБ / {stats['disk_total']:.2f} ГБ)")
        self.disk_progress['value'] = stats['disk_percent']
        
        warnings = []
        if stats['cpu'] > 80:
            warnings.append("Высокая загрузка CPU!")
        if stats['ram_percent'] > 80:
            warnings.append("Мало свободной RAM!")
        if stats['disk_percent'] > 85:
            warnings.append("Диск почти заполнен!")
        
        if warnings:
            self.status_var.set("⚠️ " + " | ".join(warnings))
        else:
            self.status_var.set("Система работает в штатном режиме")
        
        self.root.after(1000, self.update_display)
    
    def start_monitoring(self):
        self.running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.update_display()
        self.status_var.set("Мониторинг запущен")
    
    def stop_monitoring(self):
        self.running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.status_var.set("Мониторинг остановлен")

if __name__ == "__main__":
    root = tk.Tk()
    app = SystemMonitorApp(root)
    root.mainloop()