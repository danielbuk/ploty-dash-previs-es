# 🚀 EXECUTAR AGORA - Dashboard Avançado DICON

## ⚡ Início Rápido (5 minutos)

### 1️⃣ Instalar Dependências
```bash
cd dashboard_avancado_dicon
pip install -r requirements.txt
```

### 2️⃣ Executar Launcher (Recomendado)
```bash
python launcher.py
```
- **OU** clique duas vezes em `iniciar_dashboard.bat` (Windows)

### 3️⃣ Acessar Dashboards
- **Dashboard Principal**: http://localhost:8050
- **Dashboard Clustering**: http://localhost:8051

---

## 🎯 O que Você Vai Ver

### 📊 Dashboard Principal
- **KPIs em tempo real** com comparação de períodos
- **Previsões ML** para faturamento e margem
- **Gráficos interativos** de vendas por vendedor
- **Análise de produtos** com ranking de rentabilidade
- **Matriz de correlação** entre variáveis de negócio

### 🧠 Dashboard Clustering
- **Segmentação automática** de clientes (4 clusters)
- **Clustering de produtos** (5 clusters)
- **Análise PCA** para redução de dimensionalidade
- **Gráficos radar** das características dos clusters
- **Score de qualidade** do clustering

---

## 🔧 Configurações Importantes

### 📍 Banco de Dados
Verifique se as configurações em `config.py` estão corretas:
```python
DB_CONFIG = {
    'host': '10.0.0.10',      # Seu servidor Oracle
    'port': 1521,             # Porta Oracle
    'service': 'WINT',        # Nome do serviço
    'user': 'dicon',          # Usuário
    'password': 'wdicon01'    # Senha
}
```

### 🖥️ Oracle Client
Certifique-se de que o Oracle Instant Client está em:
```
C:\oracle\instantclient_23_9
```

---

## 🚨 Solução de Problemas Rápida

### ❌ Erro de Conexão Oracle
```bash
# Testar conectividade
python -c "import oracledb; print('Oracle OK')"
```

### 🌐 Dashboard não Abre
```bash
# Verificar se a porta está livre
netstat -an | findstr :8050
netstat -an | findstr :8051
```

### 📦 Dependências Faltando
```bash
# Atualizar pip e reinstalar
python -m pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

---

## 🎮 Controles do Launcher

### 🚀 Iniciar Dashboards
- Clique no botão verde para o Dashboard Principal
- Clique no botão roxo para o Dashboard Clustering

### 🛑 Parar Dashboards
- Use "Parar Todos" para encerrar todos os serviços
- Os dashboards param automaticamente ao fechar o launcher

### 🌐 Abrir no Navegador
- "Abrir Todos no Navegador" abre ambos os dashboards
- Abertura automática acontece após inicialização

---

## 📱 Funcionalidades Avançadas

### 🔮 Machine Learning
- **Previsões**: 1-12 meses à frente
- **Algoritmos**: Regressão Linear + Random Forest
- **Métricas**: R² score e erro médio quadrático

### 🎯 Clustering
- **Clientes**: 2-8 clusters configuráveis
- **Produtos**: 3-8 clusters configuráveis
- **Validação**: Score de silhueta automático

### 📊 Análises
- **Temporal**: Tendências e sazonalidade
- **Correlação**: Relacionamentos entre variáveis
- **Segmentação**: Clusters com características únicas

---

## 🎨 Personalização

### 🎨 Temas
Altere o tema em `config.py`:
```python
UI_CONFIG = {
    'theme': 'DARKLY'  # Opções: COSMO, FLATLY, JOURNAL, etc.
}
```

### 📊 Gráficos
Configure cores e estilos:
```python
CHART_CONFIG = {
    'template': 'plotly_dark',
    'height': 600,
    'primary_color': '#1F77B4'
}
```

---

## 📈 Exemplos de Uso

### 💼 Para Gestores
- **Análise de performance** por vendedor
- **Previsões de faturamento** para planejamento
- **Segmentação de clientes** para estratégias

### 👨‍💼 Para Vendedores
- **Ranking de performance** em tempo real
- **Análise de mix** de produtos vendidos
- **Comparação** com períodos anteriores

### 📦 Para Produtos
- **Clustering automático** por características
- **Análise de rentabilidade** por categoria
- **Tendências** de vendas por produto

---

## 🔄 Atualizações

### 📥 Atualizar Dados
- Os dashboards atualizam automaticamente
- Cache configurável (5 min para vendas, 1h para históricos)
- Filtros aplicados em tempo real

### 🔄 Recarregar Página
- Use F5 para recarregar completamente
- Os dados são buscados novamente do banco

---

## 📞 Suporte

### 📋 Logs
- Verifique os logs no launcher
- Logs detalhados em `dashboard_dicon.log`

### 🔍 Debug
- Modo debug ativado em desenvolvimento
- Variável de ambiente: `DICON_DASHBOARD_ENV=development`

---

## 🎉 Pronto!

Agora você tem um sistema de dashboard **10x mais poderoso** que o Power BI, com:

✅ **Machine Learning** para previsões  
✅ **Clustering automático** de clientes e produtos  
✅ **Análises avançadas** com PCA e correlações  
✅ **Interface moderna** e responsiva  
✅ **Tempo real** com cache inteligente  
✅ **Exportação** de dados e gráficos  

**🚀 Execute agora e veja a diferença!**
