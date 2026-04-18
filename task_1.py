import tkinter as tk
from tkinter import ttk
import requests
from threading import Thread

class URLCheckerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Проверка доступности URL")
        self.root.geometry("800x500")
        self.root.resizable(True, True)
        
        title = tk.Label(root, text="Проверка доступности URL", font=("Arial", 16, "bold"))
        title.pack(pady=10)
        
        frame_urls = tk.LabelFrame(root, text="Список URL для проверки", padx=10, pady=10)
        frame_urls.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.urls_text = tk.Text(frame_urls, height=8, width=80)
        self.urls_text.pack(fill="both", expand=True)
        
        default_urls = """https://github.com/
https://www.binance.com/en
https://tomtit.tomsk.ru/
https://jsonplaceholder.typicode.com/
https://moodle.tomtit-tomsk.ru/"""
        self.urls_text.insert("1.0", default_urls)
        
        frame_buttons = tk.Frame(root)
        frame_buttons.pack(pady=10)
        
        self.check_btn = tk.Button(frame_buttons, text="Проверить URL", command=self.start_check, bg="#75D639", font=("Arial", 12))
        self.check_btn.pack(side="left", padx=5)
        
        self.clear_btn = tk.Button(frame_buttons, text="Очистить результаты", command=self.clear_results, bg="#CD7D1C", font=("Arial", 12))
        self.clear_btn.pack(side="left", padx=5)
        
        frame_results = tk.LabelFrame(root, text="Результаты проверки", padx=10, pady=10)
        frame_results.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("URL", "Статус", "Код")
        self.tree = ttk.Treeview(frame_results, columns=columns, show="headings", height=10)
        
        self.tree.heading("URL", text="URL")
        self.tree.heading("Статус", text="Статус")
        self.tree.heading("Код", text="Код")
        
        self.tree.column("URL", width=400)
        self.tree.column("Статус", width=200)
        self.tree.column("Код", width=100)
        
        scrollbar = ttk.Scrollbar(frame_results, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = tk.Label(root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")
    
    def check_url_status(self, url):
        try:
            response = requests.get(url, timeout=10, allow_redirects=True)
            code = response.status_code
            
            if code == 200:
                status = "доступен"
            elif code == 403:
                status = "вход запрещен"
            elif code == 404:
                status = "не найден"
            elif 500 <= code < 600:
                status = "ошибка сервера"
            else:
                status = "доступен с кодом"
                
            return status, code
            
        except requests.exceptions.ConnectionError:
            return "не доступен", "Connection Error"
        except requests.exceptions.Timeout:
            return "не доступен (таймаут)", "Timeout"
        except Exception as e:
            return "ошибка запроса", str(e)
    
    def start_check(self):
        self.check_btn.config(state="disabled", text="Проверка...")
        self.status_var.set("Проверка URL...")
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        urls_text = self.urls_text.get("1.0", tk.END).strip()
        urls = [url.strip() for url in urls_text.splitlines() if url.strip()]
        
        thread = Thread(target=self.check_urls, args=(urls,))
        thread.daemon = True
        thread.start()
    
    def check_urls(self, urls):
        for url in urls:
            status, code = self.check_url_status(url)
            self.root.after(0, self.add_result, url, status, code)
        
        self.root.after(0, self.check_complete)
    
    def add_result(self, url, status, code):
        self.tree.insert("", "end", values=(url, status, code))
    
    def check_complete(self):
        self.check_btn.config(state="normal", text="Проверить URL")
        self.status_var.set(f"Проверка завершена. Проверено URL: {len(self.tree.get_children())}")
    
    def clear_results(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.status_var.set("Результаты очищены")

if __name__ == "__main__":
    root = tk.Tk()
    app = URLCheckerApp(root)
    root.mainloop()