# 🚀 Dashboard Avançado DICON - IA & Machine Learning

## 📋 Descrição

Este é um sistema de dashboard completo e interativo desenvolvido especificamente para análise dos dados de vendas do sistema DICON. Utiliza tecnologias de ponta como **Dash**, **Plotly**, **Scikit-learn** e **Machine Learning** para fornecer análises que vão muito além do que o Power BI pode oferecer.

## ✨ Funcionalidades Principais

### 🎯 Dashboard Principal (`app.py`)
- **KPIs em Tempo Real**: Faturamento, margem, vendedores ativos, produtos vendidos
- **Previsões com Machine Learning**: Regressão linear e Random Forest para faturamento e margem
- **Análise Temporal**: Gráficos interativos com comparação de períodos
- **Performance por Vendedor**: Ranking e análise detalhada
- **Análise de Produtos**: Top produtos por faturamento e margem
- **Matriz de Correlação**: Relacionamentos entre variáveis de negócio
- **Tabelas Interativas**: Dados detalhados com paginação

### 🧠 Dashboard Clustering (`dashboard_clustering.py`)
- **Segmentação de Clientes**: Clustering automático usando K-Means
- **Clustering de Produtos**: Agrupamento inteligente por características
- **Análise PCA**: Redução de dimensionalidade para visualização
- **Gráficos Radar**: Características dos clusters
- **Score de Silhueta**: Métrica de qualidade do clustering
- **Distribuição de Clusters**: Análise estatística dos grupos

## 🛠️ Tecnologias Utilizadas

- **Frontend**: Dash, Plotly, Bootstrap
- **Backend**: Python, Pandas, NumPy
- **Machine Learning**: Scikit-learn (K-Means, PCA, Regressão Linear, Random Forest)
- **Banco de Dados**: Oracle (via oracledb)
- **Interface**: Tkinter para o launcher

## 📦 Instalação

### 1. Pré-requisitos
- Python 3.8 ou superior
- Oracle Instant Client instalado em `C:\oracle\instantclient_23_9`
- Acesso ao banco Oracle DICON

### 2. Instalar Dependências
```bash
cd dashboard_avancado_dicon
pip install -r requirements.txt
```

### 3. Configuração do Banco
Verifique se as configurações de conexão em `app.py` e `dashboard_clustering.py` estão corretas:
```python
DB_CONFIG = dict(
    host='10.0.0.10', 
    port=1521, 
    service='WINT', 
    user='dicon', 
    password='wdicon01'
)
```

## 🚀 Como Usar

### Opção 1: Launcher Gráfico (Recomendado)
```bash
python launcher.py
```
- Interface gráfica para iniciar/parar dashboards
- Controle centralizado de todos os serviços
- Logs em tempo real
- Abertura automática no navegador

### Opção 2: Linha de Comando
```bash
# Dashboard Principal (porta 8050)
python app.py

# Dashboard Clustering (porta 8051)
python dashboard_clustering.py
```

## 🌐 Acessos

- **Dashboard Principal**: http://localhost:8050
- **Dashboard Clustering**: http://localhost:8051

## 📊 Recursos de Machine Learning

### 🔮 Previsões
- **Regressão Linear**: Para faturamento mensal
- **Random Forest**: Para margem de lucro
- **Horizonte Configurável**: 1 a 12 meses à frente
- **Métricas de Qualidade**: R² score e erro médio quadrático

### 🎯 Clustering
- **K-Means**: Algoritmo de agrupamento otimizado
- **Normalização**: StandardScaler para features numéricas
- **Seleção de Features**: Variáveis mais relevantes para cada análise
- **Validação**: Score de silhueta para qualidade dos clusters

### 📈 Análise Exploratória
- **PCA**: Redução de dimensionalidade para visualização
- **Correlações**: Matriz de relacionamentos entre variáveis
- **Distribuições**: Histogramas e gráficos de densidade
- **Tendências**: Análise temporal com decomposição

## 🎨 Interface e UX

### 🎨 Design Moderno
- Tema escuro profissional
- Componentes responsivos
- Gráficos interativos com Plotly
- Filtros intuitivos e dinâmicos

### 🔄 Interatividade
- Callbacks em tempo real
- Filtros que atualizam todos os gráficos
- Zoom, pan e hover nos gráficos
- Tabelas com paginação e ordenação

### 📱 Responsividade
- Layout adaptativo para diferentes tamanhos de tela
- Componentes que se ajustam automaticamente
- Interface otimizada para desktop e tablet

## 📈 Métricas e KPIs

### 💰 Financeiro
- Faturamento bruto e líquido
- Margem de lucro média
- Custo total e unitário
- Ticket médio por venda

### 👥 Recursos Humanos
- Vendedores ativos
- Performance individual
- Mix de produtos por vendedor
- Positivação de clientes

### 📦 Produtos
- Mix de produtos vendidos
- Produtos mais rentáveis
- Análise de margem por produto
- Segmentação por categoria

## 🔧 Configurações Avançadas

### ⚙️ Parâmetros de Clustering
- Número de clusters configurável (2-8 para clientes, 3-8 para produtos)
- Features selecionáveis para análise
- Algoritmos alternativos disponíveis (DBSCAN, Hierarchical)

### 📊 Configurações de Gráficos
- Temas personalizáveis
- Cores e estilos configuráveis
- Tamanhos e layouts adaptáveis
- Exportação para PNG/SVG

### 🗄️ Cache e Performance
- Cache de dados com TTL configurável
- Otimização de queries SQL
- Lazy loading de componentes
- Compressão de dados

## 🚨 Solução de Problemas

### ❌ Erro de Conexão Oracle
- Verifique se o Oracle Instant Client está instalado
- Confirme as credenciais de acesso
- Teste a conectividade de rede

### 🐛 Erro de Dependências
- Atualize o pip: `python -m pip install --upgrade pip`
- Instale as dependências: `pip install -r requirements.txt`
- Verifique a versão do Python

### 🌐 Dashboard não Abre
- Verifique se a porta não está em uso
- Confirme se o firewall não está bloqueando
- Teste o acesso via `http://localhost:PORT`

## 📚 Documentação Adicional

### 📖 Scikit-learn
- [Documentação Oficial](https://scikit-learn.org/)
- [Tutorial de Clustering](https://scikit-learn.org/stable/modules/clustering.html)
- [Guia de PCA](https://scikit-learn.org/stable/modules/decomposition.html#pca)

### 📊 Dash e Plotly
- [Dash Documentation](https://dash.plotly.com/)
- [Plotly Python](https://plotly.com/python/)
- [Dash Bootstrap Components](https://dash-bootstrap-components.opensource.faculty.ai/)

### 🐍 Pandas e NumPy
- [Pandas Documentation](https://pandas.pydata.org/)
- [NumPy Documentation](https://numpy.org/)

## 🤝 Contribuição

Para contribuir com melhorias:
1. Faça um fork do projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## 📄 Licença

Este projeto é desenvolvido para uso interno da empresa DICON.

## 📞 Suporte

Para dúvidas ou problemas:
- Verifique os logs no launcher
- Consulte a documentação das bibliotecas
- Analise os comentários no código

---

**Desenvolvido com ❤️ para revolucionar a análise de dados da DICON!**
