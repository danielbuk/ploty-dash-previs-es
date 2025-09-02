import dash
from dash import dcc, html, Input, Output, callback, dash_table
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from dateutil.relativedelta import relativedelta
import oracledb
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.metrics import silhouette_score
import warnings
warnings.filterwarnings('ignore')

# Configuração do Oracle
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")

# Configuração do Dash
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
app.title = "🧠 Dashboard de Clustering & Segmentação DICON"
server = app.server

# Configuração do banco
DB_CONFIG = dict(host='10.0.0.10', port=1521, service='WINT', user='dicon', password='wdicon01')

def get_db_connection():
    dsn = f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['service']}"
    try:
        conn = oracledb.connect(user=DB_CONFIG['user'], password=DB_CONFIG['password'], dsn=dsn)
        return conn
    except Exception as e:
        print(f"Erro ao conectar ao banco Oracle: {e}")
        return None

def load_client_data(data_inicio, data_fim):
    """Carrega dados de clientes para análise de segmentação"""
    conn = get_db_connection()
    if not conn:
        return pd.DataFrame()
    
    sql = f"""
    WITH CLIENTE_VENDAS AS (
        SELECT 
            C.CODCLI,
            CLI.CLIENTE,
            CLI.CGCENT,
            CLI.ENDERENT,
            CLI.BAIRROENT,
            CLI.CIDADEENT,
            CLI.UFENT,
            CLI.CEPENT,
            CLI.EMAIL,
            CLI.TELEFONE,
            COUNT(DISTINCT C.NUMPED) AS TOTAL_PEDIDOS,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT * I.PVENDA ELSE 0 END) AS FATURAMENTO_TOTAL,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT * I.VLCUSTOFIN ELSE 0 END) AS CUSTO_TOTAL,
            SUM(I.QT) AS QUANTIDADE_TOTAL,
            SUM(I.QT * P.PESOBRUTO) AS PESO_TOTAL,
            COUNT(DISTINCT I.CODPROD) AS MIX_PRODUTOS,
            COUNT(DISTINCT C.CODUSUR) AS VENDEDORES_DIFERENTES,
            MIN(C.DATA) AS PRIMEIRA_COMPRA,
            MAX(C.DATA) AS ULTIMA_COMPRA,
            AVG(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT * I.PVENDA ELSE 0 END) AS TICKET_MEDIO
        FROM PCPEDC C 
        JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
        JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
        JOIN PCCLIENT CLI ON C.CODCLI = CLI.CODCLI
        WHERE C.DATA BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') 
        AND TO_DATE('{data_fim.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
        AND C.CODFILIAL IN ('1', '98') 
        AND C.POSICAO = 'F' 
        AND C.DTCANCEL IS NULL 
        AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
        GROUP BY C.CODCLI, CLI.CLIENTE, CLI.CGCENT, CLI.ENDERENT, CLI.BAIRROENT, 
                 CLI.CIDADEENT, CLI.UFENT, CLI.CEPENT, CLI.EMAIL, CLI.TELEFONE
    )
    SELECT * FROM CLIENTE_VENDAS
    WHERE FATURAMENTO_TOTAL > 0
    ORDER BY FATURAMENTO_TOTAL DESC
    """
    
    try:
        df = pd.read_sql(sql, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Erro ao carregar dados de clientes: {e}")
        conn.close()
        return pd.DataFrame()

def load_product_clustering_data(data_inicio, data_fim):
    """Carrega dados de produtos para clustering"""
    conn = get_db_connection()
    if not conn:
        return pd.DataFrame()
    
    sql = f"""
    WITH PRODUTO_METRICAS AS (
        SELECT 
            I.CODPROD,
            P.DESCRICAO,
            P.EMBALAGEM,
            P.PESOBRUTO,
            P.PESOLIQUIDO,
            P.VLPRECO,
            P.VLCUSTOFIN,
            P.CODSEC,
            SEC.DESCRICAO AS SECAO,
            P.CODMARCA,
            MAR.DESCRICAO AS MARCA,
            COUNT(DISTINCT C.NUMPED) AS TOTAL_PEDIDOS,
            COUNT(DISTINCT C.CODCLI) AS CLIENTES_DIFERENTES,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT ELSE 0 END) AS QUANTIDADE_VENDIDA,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT * I.PVENDA ELSE 0 END) AS FATURAMENTO_TOTAL,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.QT * I.VLCUSTOFIN ELSE 0 END) AS CUSTO_TOTAL,
            AVG(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.PVENDA ELSE 0 END) AS PRECO_MEDIO,
            AVG(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN I.VLCUSTOFIN ELSE 0 END) AS CUSTO_MEDIO
        FROM PCPEDC C 
        JOIN PCPEDI I ON C.NUMPED = I.NUMPED 
        JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
        JOIN PCSECAO SEC ON P.CODSEC = SEC.CODSEC
        JOIN PCMARCA MAR ON P.CODMARCA = MAR.CODMARCA
        WHERE C.DATA BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') 
        AND TO_DATE('{data_fim.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
        AND C.CODFILIAL IN ('1', '98') 
        AND C.POSICAO = 'F' 
        AND C.DTCANCEL IS NULL 
        AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
        GROUP BY I.CODPROD, P.DESCRICAO, P.EMBALAGEM, P.PESOBRUTO, P.PESOLIQUIDO, P.VLPRECO, P.VLCUSTOFIN,
                 P.CODSEC, SEC.DESCRICAO, P.CODMARCA, MAR.DESCRICAO
    )
    SELECT * FROM PRODUTO_METRICAS
    WHERE FATURAMENTO_TOTAL > 0
    ORDER BY FATURAMENTO_TOTAL DESC
    """
    
    try:
        df = pd.read_sql(sql, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Erro ao carregar dados de produtos: {e}")
        conn.close()
        return pd.DataFrame()

def perform_client_clustering(df_clientes, n_clusters=4):
    """Realiza clustering de clientes"""
    if df_clientes.empty or len(df_clientes) < n_clusters:
        return df_clientes, None, None
    
    # Selecionar features para clustering
    features = ['TOTAL_PEDIDOS', 'FATURAMENTO_TOTAL', 'QUANTIDADE_TOTAL', 
                'MIX_PRODUTOS', 'VENDEDORES_DIFERENTES', 'TICKET_MEDIO']
    
    # Preparar dados
    X = df_clientes[features].fillna(0)
    
    # Normalizar dados
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Aplicar K-Means
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    
    # Calcular score de silhueta
    silhouette_avg = silhouette_score(X_scaled, clusters)
    
    # Adicionar clusters ao dataframe
    df_clientes['CLUSTER'] = clusters
    
    # Calcular centroides
    centroids = pd.DataFrame(scaler.inverse_transform(kmeans.cluster_centers_), columns=features)
    centroids['CLUSTER'] = range(n_clusters)
    
    return df_clientes, centroids, silhouette_avg

def perform_product_clustering(df_produtos, n_clusters=5):
    """Realiza clustering de produtos"""
    if df_produtos.empty or len(df_produtos) < n_clusters:
        return df_produtos, None, None
    
    # Selecionar features para clustering
    features = ['TOTAL_PEDIDOS', 'CLIENTES_DIFERENTES', 'QUANTIDADE_VENDIDA', 
                'FATURAMENTO_TOTAL', 'PRECO_MEDIO', 'CUSTO_MEDIO']
    
    # Preparar dados
    X = df_produtos[features].fillna(0)
    
    # Normalizar dados
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Aplicar K-Means
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)
    
    # Calcular score de silhueta
    silhouette_avg = silhouette_score(X_scaled, clusters)
    
    # Adicionar clusters ao dataframe
    df_produtos['CLUSTER'] = clusters
    
    # Calcular centroides
    centroids = pd.DataFrame(scaler.inverse_transform(kmeans.cluster_centers_), columns=features)
    centroids['CLUSTER'] = range(n_clusters)
    
    return df_produtos, centroids, silhouette_avg

def create_pca_visualization(df, features, title):
    """Cria visualização PCA para redução de dimensionalidade"""
    if df.empty or len(df) < 2:
        return go.Figure()
    
    # Preparar dados
    X = df[features].fillna(0)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Aplicar PCA
    pca = PCA(n_components=2)
    X_pca = pca.fit_transform(X_scaled)
    
    # Criar gráfico
    fig = go.Figure()
    
    if 'CLUSTER' in df.columns:
        for cluster in sorted(df['CLUSTER'].unique()):
            mask = df['CLUSTER'] == cluster
            fig.add_trace(go.Scatter(
                x=X_pca[mask, 0], y=X_pca[mask, 1],
                mode='markers',
                name=f'Cluster {cluster}',
                marker=dict(size=8, opacity=0.7)
            ))
    else:
        fig.add_trace(go.Scatter(
            x=X_pca[:, 0], y=X_pca[:, 1],
            mode='markers',
            marker=dict(size=8, opacity=0.7)
        ))
    
    fig.update_layout(
        title=title,
        xaxis_title=f'PC1 ({pca.explained_variance_ratio_[0]:.1%} da variância)',
        yaxis_title=f'PC2 ({pca.explained_variance_ratio_[1]:.1%} da variância)',
        template='plotly_dark'
    )
    
    return fig

# Layout principal
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("🧠 Dashboard de Clustering & Segmentação", className="text-center text-primary mb-4"),
            html.H3("Machine Learning Avançado para Análise de Dados", className="text-center text-light mb-4")
        ])
    ]),
    
    # Filtros
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🔧 Configurações de Clustering", className="card-title"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Data Início:"),
                            dcc.DatePickerSingle(
                                id='data-inicio-clustering',
                                date=date.today().replace(day=1),
                                display_format='DD/MM/YYYY'
                            )
                        ], width=3),
                        dbc.Col([
                            html.Label("Data Fim:"),
                            dcc.DatePickerSingle(
                                id='data-fim-clustering',
                                date=date.today(),
                                display_format='DD/MM/YYYY'
                            )
                        ], width=3),
                        dbc.Col([
                            html.Label("Clusters de Clientes:"),
                            dcc.Slider(
                                id='n-clusters-clientes',
                                min=2,
                                max=8,
                                step=1,
                                value=4,
                                marks={i: str(i) for i in range(2, 9)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], width=3),
                        dbc.Col([
                            html.Label("Clusters de Produtos:"),
                            dcc.Slider(
                                id='n-clusters-produtos',
                                min=3,
                                max=8,
                                step=1,
                                value=5,
                                marks={i: str(i) for i in range(3, 9)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], width=3)
                    ])
                ])
            ], className="mb-4")
        ])
    ]),
    
    # Métricas de qualidade do clustering
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='silhouette-clientes', className="text-success"),
                    html.P("Score Silhueta - Clientes", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='silhouette-produtos', className="text-info"),
                    html.P("Score Silhueta - Produtos", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='total-clientes', className="text-warning"),
                    html.P("Total de Clientes", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='total-produtos', className="text-danger"),
                    html.P("Total de Produtos", className="text-muted")
                ])
            ], className="text-center")
        ], width=3)
    ], className="mb-4"),
    
    # Gráficos de clustering
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("👥 Segmentação de Clientes (PCA)", className="card-title"),
                    dcc.Graph(id='grafico-pca-clientes')
                ])
            ])
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📦 Clustering de Produtos (PCA)", className="card-title"),
                    dcc.Graph(id='grafico-pca-produtos')
                ])
            ])
        ], width=6)
    ], className="mb-4"),
    
    # Análise de clusters
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📊 Características dos Clusters de Clientes", className="card-title"),
                    dcc.Graph(id='grafico-radar-clientes')
                ])
            ])
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🎯 Características dos Clusters de Produtos", className="card-title"),
                    dcc.Graph(id='grafico-radar-produtos')
                ])
            ])
        ], width=6)
    ], className="mb-4"),
    
    # Distribuição de clusters
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📈 Distribuição de Clusters", className="card-title"),
                    dcc.Graph(id='grafico-distribuicao')
                ])
            ])
        ])
    ], className="mb-4"),
    
    # Tabelas de dados
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("👥 Clientes Segmentados", className="card-title"),
                    dash_table.DataTable(
                        id='tabela-clientes',
                        columns=[
                            {"name": "Cliente", "id": "CLIENTE"},
                            {"name": "Cluster", "id": "CLUSTER"},
                            {"name": "Faturamento", "id": "FATURAMENTO_TOTAL"},
                            {"name": "Pedidos", "id": "TOTAL_PEDIDOS"},
                            {"name": "Ticket Médio", "id": "TICKET_MEDIO"}
                        ],
                        style_table={'overflowX': 'auto'},
                        style_cell={'textAlign': 'left'},
                        style_header={'backgroundColor': 'rgb(30, 30, 30)', 'color': 'white'},
                        style_data={'backgroundColor': 'rgb(50, 50, 50)', 'color': 'white'},
                        page_size=10
                    )
                ])
            ])
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📦 Produtos Clustered", className="card-title"),
                    dash_table.DataTable(
                        id='tabela-produtos',
                        columns=[
                            {"name": "Produto", "id": "DESCRICAO"},
                            {"name": "Cluster", "id": "CLUSTER"},
                            {"name": "Faturamento", "id": "FATURAMENTO_TOTAL"},
                            {"name": "Clientes", "id": "CLIENTES_DIFERENTES"},
                            {"name": "Preço Médio", "id": "PRECO_MEDIO"}
                        ],
                        style_table={'overflowX': 'auto'},
                        style_cell={'textAlign': 'left'},
                        style_header={'backgroundColor': 'rgb(30, 30, 30)', 'color': 'white'},
                        style_data={'backgroundColor': 'rgb(50, 50, 50)', 'color': 'white'},
                        page_size=10
                    )
                ])
            ])
        ], width=6)
    ])
], fluid=True, className="p-4")

# Callbacks
@app.callback(
    [Output('silhouette-clientes', 'children'),
     Output('silhouette-produtos', 'children'),
     Output('total-clientes', 'children'),
     Output('total-produtos', 'children'),
     Output('grafico-pca-clientes', 'figure'),
     Output('grafico-pca-produtos', 'figure'),
     Output('grafico-radar-clientes', 'figure'),
     Output('grafico-radar-produtos', 'figure'),
     Output('grafico-distribuicao', 'figure'),
     Output('tabela-clientes', 'data'),
     Output('tabela-produtos', 'data')],
    [Input('data-inicio-clustering', 'date'),
     Input('data-fim-clustering', 'date'),
     Input('n-clusters-clientes', 'value'),
     Input('n-clusters-produtos', 'value')]
)
def update_clustering_dashboard(data_inicio, data_fim, n_clusters_clientes, n_clusters_produtos):
    # Converter datas
    data_inicio = datetime.strptime(data_inicio.split('T')[0], '%Y-%m-%d').date()
    data_fim = datetime.strptime(data_fim.split('T')[0], '%Y-%m-%d').date()
    
    # Carregar dados
    df_clientes = load_client_data(data_inicio, data_fim)
    df_produtos = load_product_clustering_data(data_inicio, data_fim)
    
    if df_clientes.empty and df_produtos.empty:
        return "0.00", "0.00", "0", "0", {}, {}, {}, {}, {}, [], []
    
    # Clustering de clientes
    silhouette_clientes = 0.00
    if not df_clientes.empty:
        df_clientes_clustered, centroids_clientes, silhouette_clientes = perform_client_clustering(
            df_clientes, n_clusters_clientes)
        features_clientes = ['TOTAL_PEDIDOS', 'FATURAMENTO_TOTAL', 'QUANTIDADE_TOTAL', 
                           'MIX_PRODUTOS', 'VENDEDORES_DIFERENTES', 'TICKET_MEDIO']
        fig_pca_clientes = create_pca_visualization(df_clientes_clustered, features_clientes, 
                                                   "Segmentação de Clientes (PCA)")
    else:
        fig_pca_clientes = go.Figure()
    
    # Clustering de produtos
    silhouette_produtos = 0.00
    if not df_produtos.empty:
        df_produtos_clustered, centroids_produtos, silhouette_produtos = perform_product_clustering(
            df_produtos, n_clusters_produtos)
        features_produtos = ['TOTAL_PEDIDOS', 'CLIENTES_DIFERENTES', 'QUANTIDADE_VENDIDA', 
                           'FATURAMENTO_TOTAL', 'PRECO_MEDIO', 'CUSTO_MEDIO']
        fig_pca_produtos = create_pca_visualization(df_produtos_clustered, features_produtos, 
                                                   "Clustering de Produtos (PCA)")
    else:
        fig_pca_produtos = go.Figure()
    
    # Gráfico radar para clientes
    if not df_clientes.empty and 'CLUSTER' in df_clientes.columns:
        fig_radar_clientes = go.Figure()
        for cluster in sorted(df_clientes['CLUSTER'].unique()):
            cluster_data = df_clientes[df_clientes['CLUSTER'] == cluster]
            fig_radar_clientes.add_trace(go.Scatterpolar(
                r=[cluster_data['TOTAL_PEDIDOS'].mean(),
                   cluster_data['FATURAMENTO_TOTAL'].mean() / 1000,  # Em milhares
                   cluster_data['QUANTIDADE_TOTAL'].mean(),
                   cluster_data['MIX_PRODUTOS'].mean(),
                   cluster_data['VENDEDORES_DIFERENTES'].mean(),
                   cluster_data['TICKET_MEDIO'].mean()],
                theta=['Pedidos', 'Faturamento (K)', 'Quantidade', 'Mix', 'Vendedores', 'Ticket'],
                fill='toself',
                name=f'Cluster {cluster}'
            ))
        fig_radar_clientes.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, None])),
            showlegend=True,
            title="Características dos Clusters de Clientes",
            template='plotly_dark'
        )
    else:
        fig_radar_clientes = go.Figure()
    
    # Gráfico radar para produtos
    if not df_produtos.empty and 'CLUSTER' in df_produtos.columns:
        fig_radar_produtos = go.Figure()
        for cluster in sorted(df_produtos['CLUSTER'].unique()):
            cluster_data = df_produtos[df_produtos['CLUSTER'] == cluster]
            fig_radar_produtos.add_trace(go.Scatterpolar(
                r=[cluster_data['TOTAL_PEDIDOS'].mean(),
                   cluster_data['CLIENTES_DIFERENTES'].mean(),
                   cluster_data['QUANTIDADE_VENDIDA'].mean(),
                   cluster_data['FATURAMENTO_TOTAL'].mean() / 1000,  # Em milhares
                   cluster_data['PRECO_MEDIO'].mean(),
                   cluster_data['CUSTO_MEDIO'].mean()],
                theta=['Pedidos', 'Clientes', 'Quantidade', 'Faturamento (K)', 'Preço', 'Custo'],
                fill='toself',
                name=f'Cluster {cluster}'
            ))
        fig_radar_produtos.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, None])),
            showlegend=True,
            title="Características dos Clusters de Produtos",
            template='plotly_dark'
        )
    else:
        fig_radar_produtos = go.Figure()
    
    # Gráfico de distribuição
    fig_distribuicao = make_subplots(
        rows=1, cols=2,
        subplot_titles=('Distribuição de Clusters - Clientes', 'Distribuição de Clusters - Produtos')
    )
    
    if not df_clientes.empty and 'CLUSTER' in df_clientes.columns:
        cluster_counts_clientes = df_clientes['CLUSTER'].value_counts().sort_index()
        fig_distribuicao.add_trace(
            go.Bar(x=[f'Cluster {i}' for i in cluster_counts_clientes.index], 
                   y=cluster_counts_clientes.values, name='Clientes'),
            row=1, col=1
        )
    
    if not df_produtos.empty and 'CLUSTER' in df_produtos.columns:
        cluster_counts_produtos = df_produtos['CLUSTER'].value_counts().sort_index()
        fig_distribuicao.add_trace(
            go.Bar(x=[f'Cluster {i}' for i in cluster_counts_produtos.index], 
                   y=cluster_counts_produtos.values, name='Produtos'),
            row=1, col=2
        )
    
    fig_distribuicao.update_layout(
        template='plotly_dark',
        height=400,
        showlegend=False
    )
    
    # Preparar dados para tabelas
    if not df_clientes.empty and 'CLUSTER' in df_clientes.columns:
        df_tabela_clientes = df_clientes[['CLIENTE', 'CLUSTER', 'FATURAMENTO_TOTAL', 
                                        'TOTAL_PEDIDOS', 'TICKET_MEDIO']].copy()
        df_tabela_clientes['FATURAMENTO_TOTAL'] = df_tabela_clientes['FATURAMENTO_TOTAL'].apply(
            lambda x: f"R$ {x:,.2f}")
        df_tabela_clientes['TICKET_MEDIO'] = df_tabela_clientes['TICKET_MEDIO'].apply(
            lambda x: f"R$ {x:,.2f}")
        dados_clientes = df_tabela_clientes.to_dict('records')
    else:
        dados_clientes = []
    
    if not df_produtos.empty and 'CLUSTER' in df_produtos.columns:
        df_tabela_produtos = df_produtos[['DESCRICAO', 'CLUSTER', 'FATURAMENTO_TOTAL', 
                                         'CLIENTES_DIFERENTES', 'PRECO_MEDIO']].copy()
        df_tabela_produtos['FATURAMENTO_TOTAL'] = df_tabela_produtos['FATURAMENTO_TOTAL'].apply(
            lambda x: f"R$ {x:,.2f}")
        df_tabela_produtos['PRECO_MEDIO'] = df_tabela_produtos['PRECO_MEDIO'].apply(
            lambda x: f"R$ {x:,.2f}")
        dados_produtos = df_tabela_produtos.to_dict('records')
    else:
        dados_produtos = []
    
    return (
        f"{silhouette_clientes:.2f}",
        f"{silhouette_produtos:.2f}",
        f"{len(df_clientes)}",
        f"{len(df_produtos)}",
        fig_pca_clientes,
        fig_pca_produtos,
        fig_radar_clientes,
        fig_radar_produtos,
        fig_distribuicao,
        dados_clientes,
        dados_produtos
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8051)
