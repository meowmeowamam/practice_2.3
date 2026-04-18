import tkinter as tk
from tkinter import ttk, messagebox
import requests
from threading import Thread

BASE_URL = "https://api.github.com"

class GitHubApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub API Клиент")
        self.root.geometry("900x700")
        
        # Создаём вкладки
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Вкладка 1: Профиль и репозитории
        self.profile_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.profile_frame, text="Профиль и репозитории")
        self.setup_profile_tab()
        
        # Вкладка 2: Поиск репозиториев
        self.search_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.search_frame, text="Поиск репозиториев")
        self.setup_search_tab()
        
        # Статусбар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = tk.Label(root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")
    
    def setup_profile_tab(self):
        # Верхняя панель
        top_frame = tk.Frame(self.profile_frame)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text="Имя пользователя:").pack(side="left")
        self.username_entry = tk.Entry(top_frame, width=20)
        self.username_entry.pack(side="left", padx=5)
        self.username_entry.bind("<Return>", lambda e: self.load_profile())
        
        self.load_btn = tk.Button(top_frame, text="Загрузить", command=self.load_profile, bg="green", fg="white")
        self.load_btn.pack(side="left", padx=5)
        
        # Рамка с профилем
        profile_frame = tk.LabelFrame(self.profile_frame, text="Профиль пользователя", padx=10, pady=10)
        profile_frame.pack(fill="x", padx=10, pady=5)
        
        self.profile_text = tk.Text(profile_frame, height=8, width=80, state="disabled")
        self.profile_text.pack(fill="x")
        
        # Рамка с репозиториями
        repos_frame = tk.LabelFrame(self.profile_frame, text="Репозитории", padx=10, pady=10)
        repos_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Таблица репозиториев
        columns = ("Название", "Язык", "Звёзды", "Видимость", "Ссылка")
        self.repos_tree = ttk.Treeview(repos_frame, columns=columns, show="headings", height=15)
        
        self.repos_tree.heading("Название", text="Название")
        self.repos_tree.heading("Язык", text="Язык")
        self.repos_tree.heading("Звёзды", text="Звёзды")
        self.repos_tree.heading("Видимость", text="Видимость")
        self.repos_tree.heading("Ссылка", text="Ссылка")
        
        self.repos_tree.column("Название", width=200)
        self.repos_tree.column("Язык", width=100)
        self.repos_tree.column("Звёзды", width=80)
        self.repos_tree.column("Видимость", width=80)
        self.repos_tree.column("Ссылка", width=300)
        
        scrollbar = ttk.Scrollbar(repos_frame, orient="vertical", command=self.repos_tree.yview)
        self.repos_tree.configure(yscrollcommand=scrollbar.set)
        
        self.repos_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_search_tab(self):
        # Верхняя панель
        top_frame = tk.Frame(self.search_frame)
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text="Поисковый запрос:").pack(side="left")
        self.search_entry = tk.Entry(top_frame, width=40)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<Return>", lambda e: self.search_repos())
        
        self.search_btn = tk.Button(top_frame, text="Искать", command=self.search_repos, bg="green", fg="white")
        self.search_btn.pack(side="left", padx=5)
        
        # Таблица результатов поиска
        results_frame = tk.LabelFrame(self.search_frame, text="Результаты поиска", padx=10, pady=10)
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        columns = ("Название", "Звёзды", "Язык", "Ссылка")
        self.search_tree = ttk.Treeview(results_frame, columns=columns, show="headings", height=20)
        
        self.search_tree.heading("Название", text="Название")
        self.search_tree.heading("Звёзды", text="Звёзды")
        self.search_tree.heading("Язык", text="Язык")
        self.search_tree.heading("Ссылка", text="Ссылка")
        
        self.search_tree.column("Название", width=250)
        self.search_tree.column("Звёзды", width=80)
        self.search_tree.column("Язык", width=100)
        self.search_tree.column("Ссылка", width=350)
        
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def load_profile(self):
        username = self.username_entry.get().strip()
        if not username:
            messagebox.showwarning("Внимание", "Введите имя пользователя")
            return
        
        self.load_btn.config(state="disabled", text="Загрузка...")
        self.status_var.set(f"Загрузка данных пользователя {username}...")
        
        Thread(target=self.fetch_profile, args=(username,), daemon=True).start()
    
    def fetch_profile(self, username):
        try:
            # Получаем профиль
            profile_response = requests.get(f"{BASE_URL}/users/{username}", timeout=10)
            
            if profile_response.status_code == 404:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Пользователь '{username}' не найден"))
                self.root.after(0, self.reset_load_btn)
                return
            elif profile_response.status_code != 200:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка API: {profile_response.status_code}"))
                self.root.after(0, self.reset_load_btn)
                return
            
            profile_data = profile_response.json()
            
            # Получаем репозитории
            repos_response = requests.get(f"{BASE_URL}/users/{username}/repos", timeout=10)
            repos_data = repos_response.json() if repos_response.status_code == 200 else []
            
            # Обновляем UI
            self.root.after(0, self.update_profile_display, profile_data)
            self.root.after(0, self.update_repos_display, repos_data)
            self.root.after(0, self.reset_load_btn)
            self.root.after(0, lambda: self.status_var.set(f"Данные пользователя {username} загружены"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка соединения: {e}"))
            self.root.after(0, self.reset_load_btn)
    
    def update_profile_display(self, data):
        self.profile_text.config(state="normal")
        self.profile_text.delete("1.0", tk.END)
        
        profile_info = f"""Имя: {data.get('name', 'Не указано')}
Ссылка: {data['html_url']}
Репозитории: {data['public_repos']}
Gists: {data.get('public_gists', 0)}
Подписки: {data['following']}
Подписчики: {data['followers']}"""
        
        self.profile_text.insert("1.0", profile_info)
        self.profile_text.config(state="disabled")
    
    def update_repos_display(self, repos):
        for item in self.repos_tree.get_children():
            self.repos_tree.delete(item)
        
        for repo in repos:
            self.repos_tree.insert("", "end", values=(
                repo['name'],
                repo.get('language', '-'),
                repo.get('stargazers_count', 0),
                repo['visibility'],
                repo['html_url']
            ))
    
    def search_repos(self):
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Внимание", "Введите поисковый запрос")
            return
        
        self.search_btn.config(state="disabled", text="Поиск...")
        self.status_var.set(f"Поиск репозиториев по запросу '{query}'...")
        
        Thread(target=self.fetch_search_results, args=(query,), daemon=True).start()
    
    def fetch_search_results(self, query):
        try:
            response = requests.get(
                f"{BASE_URL}/search/repositories",
                params={"q": query},
                timeout=10
            )
            
            if response.status_code != 200:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка поиска: {response.status_code}"))
                self.root.after(0, self.reset_search_btn)
                return
            
            data = response.json()
            self.root.after(0, self.update_search_results, data['items'])
            self.root.after(0, lambda: self.status_var.set(f"Найдено репозиториев: {data['total_count']}"))
            self.root.after(0, self.reset_search_btn)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", f"Ошибка соединения: {e}"))
            self.root.after(0, self.reset_search_btn)
    
    def update_search_results(self, repos):
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        for repo in repos[:20]:
            self.search_tree.insert("", "end", values=(
                repo['name'],
                repo['stargazers_count'],
                repo.get('language', '-'),
                repo['html_url']
            ))
    
    def reset_load_btn(self):
        self.load_btn.config(state="normal", text="Загрузить")
    
    def reset_search_btn(self):
        self.search_btn.config(state="normal", text="Искать")

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubApp(root)
    root.mainloop()