import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
import threading
import webbrowser
import time

class DashboardLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Launcher Dashboard Avançado DICON")
        self.root.geometry("600x500")
        self.root.configure(bg='#2c3e50')
        
        # Centralizar janela
        self.root.eval('tk::PlaceWindow . center')
        
        # Variáveis
        self.processes = {}
        self.dashboard_urls = {
            "Dashboard Principal": "http://localhost:8050",
            "Dashboard Clustering": "http://localhost:8051"
        }
        
        self.setup_ui()
        
    def setup_ui(self):
        # Título principal
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame, 
            text="🚀 Dashboard Avançado DICON", 
            font=("Arial", 20, "bold"),
            fg='#ecf0f1',
            bg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Inteligência Artificial & Machine Learning",
            font=("Arial", 12),
            fg='#bdc3c7',
            bg='#2c3e50'
        )
        subtitle_label.pack()
        
        # Frame dos dashboards
        dashboard_frame = tk.Frame(self.root, bg='#2c3e50')
        dashboard_frame.pack(pady=30)
        
        # Dashboard Principal
        main_dash_frame = tk.Frame(dashboard_frame, bg='#34495e', relief='raised', bd=2)
        main_dash_frame.pack(pady=10, padx=20, fill='x')
        
        main_dash_title = tk.Label(
            main_dash_frame,
            text="📊 Dashboard Principal",
            font=("Arial", 14, "bold"),
            fg='#ecf0f1',
            bg='#34495e'
        )
        main_dash_title.pack(pady=10)
        
        main_dash_desc = tk.Label(
            main_dash_frame,
            text="Análise de vendas, previsões ML, KPIs e gráficos interativos",
            font=("Arial", 10),
            fg='#bdc3c7',
            bg='#34495e',
            wraplength=400
        )
        main_dash_desc.pack(pady=5)
        
        main_dash_btn = tk.Button(
            main_dash_frame,
            text="🚀 Iniciar Dashboard Principal",
            command=lambda: self.start_dashboard("Dashboard Principal", "app.py", 8050),
            bg='#27ae60',
            fg='white',
            font=("Arial", 12, "bold"),
            relief='flat',
            padx=20,
            pady=10
        )
        main_dash_btn.pack(pady=10)
        
        # Dashboard Clustering
        cluster_dash_frame = tk.Frame(dashboard_frame, bg='#34495e', relief='raised', bd=2)
        cluster_dash_frame.pack(pady=10, padx=20, fill='x')
        
        cluster_dash_title = tk.Label(
            cluster_dash_frame,
            text="🧠 Dashboard Clustering",
            font=("Arial", 14, "bold"),
            fg='#ecf0f1',
            bg='#34495e'
        )
        cluster_dash_title.pack(pady=10)
        
        cluster_dash_desc = tk.Label(
            cluster_dash_frame,
            text="Segmentação de clientes, clustering de produtos, análise PCA e ML",
            font=("Arial", 10),
            fg='#bdc3c7',
            bg='#34495e',
            wraplength=400
        )
        cluster_dash_desc.pack(pady=5)
        
        cluster_dash_btn = tk.Button(
            cluster_dash_frame,
            text="🧠 Iniciar Dashboard Clustering",
            command=lambda: self.start_dashboard("Dashboard Clustering", "dashboard_clustering.py", 8051),
            bg='#8e44ad',
            fg='white',
            font=("Arial", 12, "bold"),
            relief='flat',
            padx=20,
            pady=10
        )
        cluster_dash_btn.pack(pady=10)
        
        # Frame de status
        status_frame = tk.Frame(self.root, bg='#2c3e50')
        status_frame.pack(pady=20)
        
        self.status_label = tk.Label(
            status_frame,
            text="Status: Aguardando inicialização...",
            font=("Arial", 10),
            fg='#f39c12',
            bg='#2c3e50'
        )
        self.status_label.pack()
        
        # Botões de controle
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(pady=10)
        
        stop_all_btn = tk.Button(
            control_frame,
            text="🛑 Parar Todos",
            command=self.stop_all_dashboards,
            bg='#e74c3c',
            fg='white',
            font=("Arial", 10, "bold"),
            relief='flat',
            padx=15,
            pady=5
        )
        stop_all_btn.pack(side='left', padx=5)
        
        open_all_btn = tk.Button(
            control_frame,
            text="🌐 Abrir Todos no Navegador",
            command=self.open_all_dashboards,
            bg='#3498db',
            fg='white',
            font=("Arial", 10, "bold"),
            relief='flat',
            padx=15,
            pady=5
        )
        open_all_btn.pack(side='left', padx=5)
        
        # Frame de logs
        log_frame = tk.Frame(self.root, bg='#2c3e50')
        log_frame.pack(pady=10, fill='both', expand=True)
        
        log_label = tk.Label(
            log_frame,
            text="Logs de Execução:",
            font=("Arial", 10, "bold"),
            fg='#ecf0f1',
            bg='#2c3e50'
        )
        log_label.pack(anchor='w', padx=20)
        
        # Área de logs
        self.log_text = tk.Text(
            log_frame,
            height=8,
            width=70,
            bg='#34495e',
            fg='#ecf0f1',
            font=("Consolas", 9),
            relief='sunken',
            bd=2
        )
        self.log_text.pack(padx=20, pady=5, fill='both', expand=True)
        
        # Scrollbar para logs
        log_scrollbar = tk.Scrollbar(self.log_text)
        log_scrollbar.pack(side='right', fill='y')
        self.log_text.config(yscrollcommand=log_scrollbar.set)
        log_scrollbar.config(command=self.log_text.yview)
        
    def log_message(self, message):
        """Adiciona mensagem ao log"""
        timestamp = time.strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update()
        
    def start_dashboard(self, name, script_name, port):
        """Inicia um dashboard específico"""
        if name in self.processes and self.processes[name].poll() is None:
            self.log_message(f"⚠️ {name} já está em execução!")
            return
            
        try:
            # Verificar se o arquivo existe
            script_path = os.path.join(os.path.dirname(__file__), script_name)
            if not os.path.exists(script_path):
                self.log_message(f"❌ Erro: Arquivo {script_name} não encontrado!")
                return
            
            # Iniciar processo
            self.log_message(f"🚀 Iniciando {name} na porta {port}...")
            
            # Usar pythonw no Windows para executar sem console
            if os.name == 'nt':
                process = subprocess.Popen(
                    [sys.executable, script_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    creationflags=subprocess.CREATE_NO_WINDOW
                )
            else:
                process = subprocess.Popen(
                    [sys.executable, script_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
            
            self.processes[name] = process
            
            # Aguardar um pouco para o servidor inicializar
            self.root.after(3000, lambda: self.check_dashboard_status(name, port))
            
            self.log_message(f"✅ {name} iniciado com PID: {process.pid}")
            self.status_label.config(text=f"Status: {name} em execução", fg='#27ae60')
            
        except Exception as e:
            self.log_message(f"❌ Erro ao iniciar {name}: {str(e)}")
            
    def check_dashboard_status(self, name, port):
        """Verifica se o dashboard está rodando"""
        try:
            import requests
            response = requests.get(f"http://localhost:{port}", timeout=5)
            if response.status_code == 200:
                self.log_message(f"✅ {name} está rodando na porta {port}")
                # Abrir no navegador automaticamente
                self.root.after(1000, lambda: webbrowser.open(f"http://localhost:{port}"))
            else:
                self.log_message(f"⚠️ {name} não respondeu corretamente na porta {port}")
        except:
            self.log_message(f"⏳ {name} ainda está inicializando na porta {port}...")
            # Tentar novamente em 2 segundos
            self.root.after(2000, lambda: self.check_dashboard_status(name, port))
            
    def stop_all_dashboards(self):
        """Para todos os dashboards em execução"""
        for name, process in self.processes.items():
            if process.poll() is None:
                try:
                    process.terminate()
                    process.wait(timeout=5)
                    self.log_message(f"🛑 {name} parado com sucesso")
                except:
                    process.kill()
                    self.log_message(f"💀 {name} forçado a parar")
        
        self.processes.clear()
        self.status_label.config(text="Status: Todos os dashboards parados", fg='#e74c3c')
        
    def open_all_dashboards(self):
        """Abre todos os dashboards no navegador"""
        for name, url in self.dashboard_urls.items():
            if name in self.processes and self.processes[name].poll() is None:
                try:
                    webbrowser.open(url)
                    self.log_message(f"🌐 {name} aberto no navegador")
                except Exception as e:
                    self.log_message(f"❌ Erro ao abrir {name}: {str(e)}")
            else:
                self.log_message(f"⚠️ {name} não está rodando")
                
    def on_closing(self):
        """Função executada ao fechar a aplicação"""
        if self.processes:
            result = messagebox.askyesno(
                "Confirmar Saída",
                "Existem dashboards rodando. Deseja parar todos antes de sair?"
            )
            if result:
                self.stop_all_dashboards()
        self.root.destroy()

def main():
    root = tk.Tk()
    app = DashboardLauncher(root)
    
    # Configurar função de fechamento
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # Configurar estilo
    style = ttk.Style()
    style.theme_use('clam')
    
    # Iniciar loop principal
    root.mainloop()

if __name__ == "__main__":
    main()
