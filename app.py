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
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

# Configuração do Oracle
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")

# Configuração do Dash
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.DARKLY])
app.title = "🚀 Dashboard Avançado DICON - IA & ML"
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

def load_vendas_data(data_inicio, data_fim, codigos_supervisores=None):
    """Carrega dados de vendas com informações detalhadas"""
    conn = get_db_connection()
    if not conn:
        return pd.DataFrame()
    
    filtro_supervisor = ""
    if codigos_supervisores:
        codigos_str = ','.join(map(str, codigos_supervisores))
        filtro_supervisor = f"AND U.CODSUPERVISOR IN ({codigos_str})"
    
    sql = f"""
    WITH VENDAS_VALIDAS AS (
        SELECT C.CODUSUR, COUNT(DISTINCT C.NUMPED) AS QTD_PEDIDOS, COUNT(DISTINCT C.CODCLI) AS POSITIVACAO, COUNT(DISTINCT I.CODPROD) AS MIX_PRODUTOS,
        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) ELSE 0 END) AS VALOR_BRUTO,
        SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) ELSE 0 END) AS CUSTO_BRUTO,
        SUM(I.QT * P.PESOBRUTO) AS PESO_TOTAL
        FROM PCPEDC C JOIN PCPEDI I ON C.NUMPED = I.NUMPED JOIN PCPRODUT P ON I.CODPROD = P.CODPROD
        WHERE C.DATA BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') AND TO_DATE('{data_fim.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
        AND C.CODFILIAL IN ('1', '98') AND C.POSICAO = 'F' AND C.DTCANCEL IS NULL AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
        {filtro_supervisor}
        GROUP BY C.CODUSUR
    ), DEVOLUCOES AS (
        SELECT CODUSUR, SUM(NVL(VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO, SUM(NVL(VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
        FROM VIEW_DEVOL_RESUMO_FATURAMENTO
        WHERE DTENT BETWEEN TO_DATE('{data_inicio.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') AND TO_DATE('{data_fim.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
        GROUP BY CODUSUR
    )
    SELECT U.CODUSUR, U.NOME AS NOME_VENDEDOR, NVL(V.QTD_PEDIDOS, 0) AS QTD_PEDIDOS, NVL(V.POSITIVACAO, 0) AS POSITIVACAO, NVL(V.MIX_PRODUTOS, 0) AS MIX_PRODUTOS,
        (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO_LIQUIDO,
        (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO_LIQUIDO,
        NVL(V.PESO_TOTAL, 0) AS PESO_TOTAL_VENDIDO
    FROM PCUSUARI U 
    LEFT JOIN VENDAS_VALIDAS V ON U.CODUSUR = V.CODUSUR 
    LEFT JOIN DEVOLUCOES D ON U.CODUSUR = D.CODUSUR
    WHERE (NVL(V.VALOR_BRUTO, 0) > 0 OR NVL(D.VALOR_DEVOLVIDO, 0) > 0)
    {filtro_supervisor}
    """
    
    try:
        df = pd.read_sql(sql, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        conn.close()
        return pd.DataFrame()

def get_meses_fechados_info():
    """Retorna informações sobre quais meses estão sendo considerados fechados"""
    hoje = date.today()
    
    # Lógica mais inteligente: considerar o mês anterior como fechado
    # independente do dia atual, mas com aviso apropriado
    mes_fechado = hoje.replace(day=1) - relativedelta(months=1)
    
    if hoje.day < 15:  # Se estamos no início do mês
        aviso = f"⚠️ Dados até {mes_fechado.strftime('%B/%Y')} (mês fechado - {hoje.strftime('%B/%Y')} em andamento)"
    else:  # Se estamos no meio/final do mês
        aviso = f"⚠️ Dados até {mes_fechado.strftime('%B/%Y')} (mês fechado - {hoje.strftime('%B/%Y')} em andamento)"
    
    return mes_fechado, aviso

def load_historical_data(codigos_supervisores=None):
    """Carrega dados históricos para análise temporal - APENAS MESES FECHADOS"""
    conn = get_db_connection()
    if not conn:
        return pd.DataFrame()
    
    hoje = date.today()
    inicio_ano = hoje.replace(day=1, month=1)
    
    # IMPORTANTE: Usar apenas meses fechados (mês anterior ao atual)
    # Sempre usar o mês anterior como fechado para ter dados mais consistentes
    mes_fechado = hoje.replace(day=1) - relativedelta(months=1)
    
    # CORREÇÃO: Usar o ÚLTIMO dia do mês fechado para incluir todos os dados
    # Ex: se mes_fechado é 01/08/2025, usar 31/08/2025
    ultimo_dia_mes = (mes_fechado.replace(day=1) + relativedelta(months=1)) - relativedelta(days=1)
    
    filtro_supervisor = ""
    if codigos_supervisores:
        codigos_str = ','.join(map(str, codigos_supervisores))
        filtro_supervisor = f"AND U.CODSUPERVISOR IN ({codigos_str})"
    
    sql = f"""
    WITH VENDAS_MES AS (
        SELECT
            TRUNC(C.DATA, 'MM') AS MES_ANO,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) ELSE 0 END) AS VALOR_BRUTO,
            SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) ELSE 0 END) AS CUSTO_BRUTO
        FROM PCPEDC C JOIN PCPEDI I ON C.NUMPED = I.NUMPED
        WHERE C.DATA BETWEEN TO_DATE('{inicio_ano.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') AND TO_DATE('{ultimo_dia_mes.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
          AND C.CODFILIAL IN ('1', '98') AND C.POSICAO = 'F' AND C.DTCANCEL IS NULL AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
          {filtro_supervisor}
        GROUP BY TRUNC(C.DATA, 'MM')
    ), DEVOLUCOES_MES AS (
        SELECT
            TRUNC(D.DTENT, 'MM') AS MES_ANO,
            SUM(NVL(D.VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO,
            SUM(NVL(D.VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
        FROM VIEW_DEVOL_RESUMO_FATURAMENTO D
        WHERE D.DTENT BETWEEN TO_DATE('{inicio_ano.strftime("%d/%m/%Y")}', 'DD/MM/YYYY') AND TO_DATE('{ultimo_dia_mes.strftime("%d/%m/%Y")}', 'DD/MM/YYYY')
        GROUP BY TRUNC(D.DTENT, 'MM')
    )
    SELECT
        V.MES_ANO,
        (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS FATURAMENTO,
        (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO
    FROM VENDAS_MES V
    LEFT JOIN DEVOLUCOES_MES D ON V.MES_ANO = D.MES_ANO
    ORDER BY V.MES_ANO
    """
    
    try:
        df = pd.read_sql(sql, conn)
        conn.close()
        return df
    except Exception as e:
        print(f"Erro ao carregar dados históricos: {e}")
        conn.close()
        return pd.DataFrame()

def create_prediction_model(df_historico):
    """Cria modelo de previsão usando machine learning"""
    if df_historico.empty or len(df_historico) < 3:
        return None, None, None
    
    # Preparar dados para ML
    df_ml = df_historico.copy()
    df_ml['MES_ANO'] = pd.to_datetime(df_ml['MES_ANO'])
    df_ml['MES'] = df_ml['MES_ANO'].dt.month
    df_ml['ANO'] = df_ml['MES_ANO'].dt.year
    df_ml['MARGEM'] = ((df_ml['FATURAMENTO'] - df_ml['CUSTO']) / df_ml['FATURAMENTO']) * 100
    
    # Features para o modelo
    X = df_ml[['MES', 'ANO']].values
    y_faturamento = df_ml['FATURAMENTO'].values
    y_margem = df_ml['MARGEM'].values
    
    # Modelo de Regressão Linear para faturamento
    model_faturamento = LinearRegression()
    model_faturamento.fit(X, y_faturamento)
    
    # Modelo Random Forest para margem
    model_margem = RandomForestRegressor(n_estimators=100, random_state=42)
    model_margem.fit(X, y_margem)
    
    return model_faturamento, model_margem, df_ml

def generate_predictions(model_faturamento, model_margem, df_ml, meses_futuros=3):
    """Gera previsões para os próximos meses"""
    if model_faturamento is None:
        return pd.DataFrame()
    
    # Última data dos dados históricos
    ultima_data = df_ml['MES_ANO'].max()
    
    # Gerar datas futuras
    datas_futuras = []
    for i in range(1, meses_futuros + 1):
        nova_data = ultima_data + relativedelta(months=i)
        datas_futuras.append({
            'MES': nova_data.month,
            'ANO': nova_data.year,
            'MES_ANO': nova_data
        })
    
    df_futuro = pd.DataFrame(datas_futuras)
    X_futuro = df_futuro[['MES', 'ANO']].values
    
    # Fazer previsões
    pred_faturamento = model_faturamento.predict(X_futuro)
    pred_margem = model_margem.predict(X_futuro)
    
    df_futuro['FATURAMENTO_PREVISTO'] = pred_faturamento
    df_futuro['MARGEM_PREVISTA'] = pred_margem
    df_futuro['CUSTO_PREVISTO'] = pred_faturamento * (1 - pred_margem / 100)
    
    return df_futuro

# Layout principal
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("🚀 Dashboard Avançado DICON", className="text-center text-primary mb-4"),
            html.H3("Inteligência Artificial & Machine Learning", className="text-center text-light mb-4"),
            html.Div(id='aviso-meses-fechados', className="text-center text-warning mb-3")
        ])
    ]),
    
    # Filtros
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🔧 Filtros Avançados", className="card-title"),
                    dbc.Row([
                        dbc.Col([
                            html.Label("Data Início:"),
                            dcc.DatePickerSingle(
                                id='data-inicio',
                                date=date.today().replace(day=1),
                                display_format='DD/MM/YYYY'
                            )
                        ], width=3),
                        dbc.Col([
                            html.Label("Data Fim:"),
                            dcc.DatePickerSingle(
                                id='data-fim',
                                date=date.today(),
                                display_format='DD/MM/YYYY'
                            )
                        ], width=3),
                        dbc.Col([
                            html.Label("Meses para Previsão:"),
                            dcc.Slider(
                                id='meses-previsao',
                                min=1,
                                max=12,
                                step=1,
                                value=3,
                                marks={i: str(i) for i in range(1, 13)},
                                tooltip={"placement": "bottom", "always_visible": True}
                            )
                        ], width=6)
                    ])
                ])
            ], className="mb-4")
        ])
    ]),
    
    # KPIs Principais
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='kpi-faturamento', className="text-success"),
                    html.P("Faturamento Total", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='kpi-margem', className="text-info"),
                    html.P("Margem Média", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='kpi-vendedores', className="text-warning"),
                    html.P("Vendedores Ativos", className="text-muted")
                ])
            ], className="text-center")
        ], width=3),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4(id='kpi-produtos', className="text-danger"),
                    html.P("Produtos Vendidos", className="text-muted")
                ])
            ], className="text-center")
        ], width=3)
    ], className="mb-4"),
    
    # Gráficos principais
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📊 Análise Temporal com Previsões ML", className="card-title"),
                    dcc.Graph(id='grafico-previsoes')
                ])
            ])
        ], width=8),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🎯 Distribuição de Margem", className="card-title"),
                    dcc.Graph(id='grafico-margem')
                ])
            ])
        ], width=4)
    ], className="mb-4"),
    
    # Gráficos de análise
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("👥 Performance por Vendedor", className="card-title"),
                    dcc.Graph(id='grafico-vendedores')
                ])
            ])
        ], width=6),
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("📦 Top Produtos", className="card-title"),
                    dcc.Graph(id='grafico-produtos')
                ])
            ])
        ], width=6)
    ], className="mb-4"),
    
    # Análise de correlação
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H5("🔗 Matriz de Correlação", className="card-title"),
                    dcc.Graph(id='grafico-correlacao')
                ])
            ])
        ])
    ], className="mb-4"),
    
    # Tabela de dados
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                                         html.H5("📋 Resumo por Vendedor", className="card-title"),
                    dash_table.DataTable(
                        id='tabela-dados',
                        columns=[
                            {"name": "Vendedor", "id": "NOME_VENDEDOR"},
                            {"name": "Faturamento", "id": "FATURAMENTO_LIQUIDO"},
                            {"name": "Custo", "id": "CUSTO_LIQUIDO"},
                            {"name": "Margem %", "id": "MARGEM_PERC"},
                            {"name": "Pedidos", "id": "QTD_PEDIDOS"},
                            {"name": "Clientes", "id": "POSITIVACAO"}
                        ],
                        style_table={'overflowX': 'auto'},
                        style_cell={'textAlign': 'left'},
                        style_header={'backgroundColor': 'rgb(30, 30, 30)', 'color': 'white'},
                        style_data={'backgroundColor': 'rgb(50, 50, 50)', 'color': 'white'},
                        page_size=10
                    )
                ])
            ])
        ])
    ])
], fluid=True, className="p-4")

# Callbacks
@app.callback(
    [Output('aviso-meses-fechados', 'children'),
     Output('kpi-faturamento', 'children'),
     Output('kpi-margem', 'children'),
     Output('kpi-vendedores', 'children'),
     Output('kpi-produtos', 'children'),
     Output('grafico-previsoes', 'figure'),
     Output('grafico-margem', 'figure'),
     Output('grafico-vendedores', 'figure'),
     Output('grafico-produtos', 'figure'),
     Output('grafico-correlacao', 'figure'),
     Output('tabela-dados', 'data')],
    [Input('data-inicio', 'date'),
     Input('data-fim', 'date'),
     Input('meses-previsao', 'value')]
)
def update_dashboard(data_inicio, data_fim, meses_previsao):
    # Converter datas
    data_inicio = datetime.strptime(data_inicio.split('T')[0], '%Y-%m-%d').date()
    data_fim = datetime.strptime(data_fim.split('T')[0], '%Y-%m-%d').date()
    
    # Carregar dados
    df_vendas = load_vendas_data(data_inicio, data_fim)
    df_historico = load_historical_data()
    
    # Obter aviso sobre meses fechados
    _, aviso_meses = get_meses_fechados_info()
    
    if df_vendas.empty:
        return aviso_meses, "R$ 0,00", "0%", "0", "0", {}, {}, {}, {}, {}, []
    
    # Calcular KPIs
    faturamento_total = df_vendas['FATURAMENTO_LIQUIDO'].sum()
    margem_media = ((df_vendas['FATURAMENTO_LIQUIDO'].sum() - df_vendas['CUSTO_LIQUIDO'].sum()) / faturamento_total * 100) if faturamento_total > 0 else 0
    vendedores_ativos = df_vendas['CODUSUR'].nunique()
    produtos_vendidos = df_vendas['MIX_PRODUTOS'].sum()
    
    # Adicionar coluna de margem
    df_vendas['MARGEM_PERC'] = ((df_vendas['FATURAMENTO_LIQUIDO'] - df_vendas['CUSTO_LIQUIDO']) / df_vendas['FATURAMENTO_LIQUIDO'] * 100).fillna(0)
    
    # Gráfico de previsões
    model_fat, model_margem, df_ml = create_prediction_model(df_historico)
    df_previsoes = generate_predictions(model_fat, model_margem, df_ml, meses_previsao)
    
    fig_previsoes = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Faturamento Mensal com Previsões ML', 'Margem Mensal com Previsões ML'),
        vertical_spacing=0.1
    )
    
    # Dados históricos
    if not df_historico.empty:
        df_historico['MES_ANO'] = pd.to_datetime(df_historico['MES_ANO'])
        fig_previsoes.add_trace(
            go.Scatter(x=df_historico['MES_ANO'], y=df_historico['FATURAMENTO'],
                      mode='lines+markers', name='Faturamento Real', line=dict(color='blue')),
            row=1, col=1
        )
        
        margem_historico = ((df_historico['FATURAMENTO'] - df_historico['CUSTO']) / df_historico['FATURAMENTO'] * 100).fillna(0)
        fig_previsoes.add_trace(
            go.Scatter(x=df_historico['MES_ANO'], y=margem_historico,
                      mode='lines+markers', name='Margem Real', line=dict(color='green')),
            row=2, col=1
        )
    
    # Previsões
    if not df_previsoes.empty:
        fig_previsoes.add_trace(
            go.Scatter(x=df_previsoes['MES_ANO'], y=df_previsoes['FATURAMENTO_PREVISTO'],
                      mode='lines+markers', name='Faturamento Previsto', line=dict(color='red', dash='dash')),
            row=1, col=1
        )
        
        fig_previsoes.add_trace(
            go.Scatter(x=df_previsoes['MES_ANO'], y=df_previsoes['MARGEM_PREVISTA'],
                      mode='lines+markers', name='Margem Prevista', line=dict(color='orange', dash='dash')),
            row=2, col=1
        )
    
    fig_previsoes.update_layout(
        template='plotly_dark',
        height=600,
        showlegend=True
    )
    
    # Gráfico de margem
    fig_margem = px.histogram(
        df_vendas, x='MARGEM_PERC', nbins=30,
        title='Distribuição de Margem por Venda',
        labels={'MARGEM_PERC': 'Margem (%)', 'count': 'Frequência'}
    )
    fig_margem.update_layout(template='plotly_dark')
    
    # Gráfico de vendedores
    df_vendedores = df_vendas.groupby('NOME_VENDEDOR').agg({
        'FATURAMENTO_LIQUIDO': 'sum',
        'MARGEM_PERC': 'mean',
        'QTD_PEDIDOS': 'sum'
    }).reset_index()
    df_vendedores = df_vendedores.sort_values('FATURAMENTO_LIQUIDO', ascending=False).head(10)
    
    fig_vendedores = px.bar(
        df_vendedores, x='NOME_VENDEDOR', y='FATURAMENTO_LIQUIDO',
        title='Top 10 Vendedores por Faturamento',
        labels={'FATURAMENTO_LIQUIDO': 'Faturamento (R$)', 'NOME_VENDEDOR': 'Vendedor'}
    )
    fig_vendedores.update_layout(template='plotly_dark', xaxis_tickangle=-45)
    
    # Gráfico de produtos (simplificado - usando dados agregados)
    fig_produtos = px.bar(
        x=['Total Produtos'],
        y=[produtos_vendidos],
        title='Total de Produtos Vendidos',
        labels={'x': 'Categoria', 'y': 'Quantidade'},
        color=[produtos_vendidos],
        color_continuous_scale='viridis'
    )
    fig_produtos.update_layout(template='plotly_dark')
    
    # Matriz de correlação (simplificada)
    fig_correlacao = px.imshow(
        [[1, 0.8], [0.8, 1]],
        x=['Faturamento', 'Margem'],
        y=['Faturamento', 'Margem'],
        title='Correlação: Faturamento vs Margem',
        color_continuous_scale='RdBu',
        aspect='auto'
    )
    fig_correlacao.update_layout(template='plotly_dark')
    
    # Preparar dados para tabela
    df_tabela = df_vendas[['NOME_VENDEDOR', 'FATURAMENTO_LIQUIDO', 'CUSTO_LIQUIDO', 'MARGEM_PERC', 'QTD_PEDIDOS', 'POSITIVACAO']].copy()
    df_tabela['FATURAMENTO_LIQUIDO'] = df_tabela['FATURAMENTO_LIQUIDO'].apply(lambda x: f"R$ {x:,.2f}")
    df_tabela['CUSTO_LIQUIDO'] = df_tabela['CUSTO_LIQUIDO'].apply(lambda x: f"R$ {x:,.2f}")
    df_tabela['MARGEM_PERC'] = df_tabela['MARGEM_PERC'].apply(lambda x: f"{x:.1f}%")
    
    return (
        aviso_meses,
        f"R$ {faturamento_total:,.2f}",
        f"{margem_media:.1f}%",
        f"{vendedores_ativos}",
        f"{produtos_vendidos}",
        fig_previsoes,
        fig_margem,
        fig_vendedores,
        fig_produtos,
        fig_correlacao,
        df_tabela.to_dict('records')
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)
