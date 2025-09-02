# 🚀 Configurações do Dashboard Avançado DICON
# Arquivo centralizado para todas as configurações

import os
from datetime import date

# =============================================================================
# CONFIGURAÇÕES DO BANCO DE DADOS
# =============================================================================

# Configurações de conexão Oracle
DB_CONFIG = {
    'host': '10.0.0.10',
    'port': 1521,
    'service': 'WINT',
    'user': 'dicon',
    'password': 'wdicon01'
}

# Caminho do Oracle Instant Client
ORACLE_CLIENT_PATH = r"C:\oracle\instantclient_23_9"

# =============================================================================
# CONFIGURAÇÕES DOS DASHBOARDS
# =============================================================================

# Portas dos dashboards
DASHBOARD_PORTS = {
    'principal': 8050,
    'clustering': 8051
}

# Configurações de cache (em segundos)
CACHE_CONFIG = {
    'dados_vendas': 300,      # 5 minutos
    'dados_historicos': 3600,  # 1 hora
    'supervisores': 3600,      # 1 hora
    'dados_clientes': 300,     # 5 minutos
    'dados_produtos': 300      # 5 minutos
}

# =============================================================================
# CONFIGURAÇÕES DE MACHINE LEARNING
# =============================================================================

# Configurações de clustering
CLUSTERING_CONFIG = {
    'clientes': {
        'min_clusters': 2,
        'max_clusters': 8,
        'default_clusters': 4,
        'features': ['TOTAL_PEDIDOS', 'FATURAMENTO_TOTAL', 'QUANTIDADE_TOTAL', 
                    'MIX_PRODUTOS', 'VENDEDORES_DIFERENTES', 'TICKET_MEDIO']
    },
    'produtos': {
        'min_clusters': 3,
        'max_clusters': 8,
        'default_clusters': 5,
        'features': ['TOTAL_PEDIDOS', 'CLIENTES_DIFERENTES', 'QUANTIDADE_VENDIDA', 
                    'FATURAMENTO_TOTAL', 'PRECO_MEDIO', 'CUSTO_MEDIO']
    }
}

# Configurações de previsão
PREDICTION_CONFIG = {
    'min_meses': 1,
    'max_meses': 12,
    'default_meses': 3,
    'min_dados_historicos': 3,  # Mínimo de meses para treinar o modelo
    'random_state': 42
}

# Configurações de algoritmos ML
ML_CONFIG = {
    'regression': {
        'model_type': 'LinearRegression',
        'params': {}
    },
    'clustering': {
        'model_type': 'KMeans',
        'params': {
            'n_init': 10,
            'random_state': 42
        }
    }
}

# =============================================================================
# CONFIGURAÇÕES DE INTERFACE
# =============================================================================

# Tema e cores
UI_CONFIG = {
    'theme': 'DARKLY',  # Opções: DARKLY, COSMO, FLATLY, JOURNAL, LUMEN, MATERIA, PULSE, SANDSTONE, SIMPLEX, SKETCHY, SPACELAB, SUPERHERO, UNITED, YETI
    'primary_color': '#1F77B4',
    'secondary_color': '#FF7F0E',
    'success_color': '#2CA02C',
    'warning_color': '#D62728',
    'info_color': '#9467BD',
    'light_color': '#8C564B'
}

# Configurações de gráficos
CHART_CONFIG = {
    'template': 'plotly_dark',
    'height': 600,
    'width': None,  # None para responsivo
    'showlegend': True,
    'margin': {'t': 10, 'l': 0, 'r': 0, 'b': 0}
}

# Configurações de tabelas
TABLE_CONFIG = {
    'page_size': 10,
    'style_table': {'overflowX': 'auto'},
    'style_cell': {'textAlign': 'left'},
    'style_header': {'backgroundColor': 'rgb(30, 30, 30)', 'color': 'white'},
    'style_data': {'backgroundColor': 'rgb(50, 50, 50)', 'color': 'white'}
}

# =============================================================================
# CONFIGURAÇÕES DE FILTROS
# =============================================================================

# Filtros padrão
DEFAULT_FILTERS = {
    'data_inicio': date.today().replace(day=1),
    'data_fim': date.today(),
    'filiais': ['1', '98'],
    'condicoes_venda_excluidas': [4, 8, 10, 13, 20, 98, 99],
    'posicao_pedido': 'F'
}

# Configurações de supervisores
SUPERVISOR_CONFIG = {
    'codigos_ativos': [1, 2, 3, 4, 5, 7],
    'ordenacao': 'NOME'
}

# =============================================================================
# CONFIGURAÇÕES DE PERFORMANCE
# =============================================================================

# Configurações de queries
QUERY_CONFIG = {
    'timeout': 30,  # segundos
    'max_rows': 10000,  # máximo de linhas retornadas
    'chunk_size': 1000  # tamanho do chunk para processamento
}

# Configurações de processamento
PROCESSING_CONFIG = {
    'parallel_processing': False,  # Processamento paralelo (experimental)
    'memory_limit': '2GB',  # Limite de memória
    'log_level': 'INFO'  # Nível de log
}

# =============================================================================
# CONFIGURAÇÕES DE EXPORTAÇÃO
# =============================================================================

# Formatos de exportação
EXPORT_CONFIG = {
    'formats': ['csv', 'excel', 'json'],
    'date_format': '%d/%m/%Y',
    'number_format': {
        'decimal_separator': ',',
        'thousands_separator': '.',
        'decimal_places': 2
    },
    'currency_symbol': 'R$'
}

# =============================================================================
# CONFIGURAÇÕES DE LOG
# =============================================================================

# Configurações de logging
LOG_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'dashboard_dicon.log',
    'max_size': '10MB',
    'backup_count': 5
}

# =============================================================================
# CONFIGURAÇÕES DE SEGURANÇA
# =============================================================================

# Configurações de segurança
SECURITY_CONFIG = {
    'enable_authentication': False,  # Autenticação de usuários
    'session_timeout': 3600,  # Timeout da sessão em segundos
    'max_login_attempts': 3,  # Máximo de tentativas de login
    'password_min_length': 8  # Tamanho mínimo da senha
}

# =============================================================================
# FUNÇÕES DE CONFIGURAÇÃO
# =============================================================================

def get_db_connection_string():
    """Retorna a string de conexão do banco"""
    return f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['service']}"

def get_dashboard_url(dashboard_type):
    """Retorna a URL do dashboard especificado"""
    if dashboard_type in DASHBOARD_PORTS:
        return f"http://localhost:{DASHBOARD_PORTS[dashboard_type]}"
    return None

def get_cache_ttl(cache_type):
    """Retorna o TTL do cache especificado"""
    return CACHE_CONFIG.get(cache_type, 300)

def get_ml_params(algorithm_type):
    """Retorna os parâmetros do algoritmo ML especificado"""
    return ML_CONFIG.get(algorithm_type, {}).get('params', {})

def is_development_mode():
    """Verifica se está em modo de desenvolvimento"""
    return os.getenv('DICON_DASHBOARD_ENV', 'production') == 'development'

def get_debug_mode():
    """Retorna se o debug está ativado"""
    return is_development_mode()

# =============================================================================
# VALIDAÇÃO DE CONFIGURAÇÕES
# =============================================================================

def validate_config():
    """Valida as configurações do sistema"""
    errors = []
    
    # Validar configurações do banco
    if not all(key in DB_CONFIG for key in ['host', 'port', 'service', 'user', 'password']):
        errors.append("Configurações do banco incompletas")
    
    # Validar portas dos dashboards
    if DASHBOARD_PORTS['principal'] == DASHBOARD_PORTS['clustering']:
        errors.append("Portas dos dashboards devem ser diferentes")
    
    # Validar configurações de ML
    if CLUSTERING_CONFIG['clientes']['min_clusters'] >= CLUSTERING_CONFIG['clientes']['max_clusters']:
        errors.append("Configuração de clusters de clientes inválida")
    
    if CLUSTERING_CONFIG['produtos']['min_clusters'] >= CLUSTERING_CONFIG['produtos']['max_clusters']:
        errors.append("Configuração de clusters de produtos inválida")
    
    return errors

# Executar validação ao importar o módulo
if __name__ == "__main__":
    errors = validate_config()
    if errors:
        print("❌ Erros de configuração encontrados:")
        for error in errors:
            print(f"   - {error}")
    else:
        print("✅ Configurações válidas!")
