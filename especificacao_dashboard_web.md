# Especificação Técnica e Funcional: Web App Financial Dashboard (Interactive Canvas & Web)

## 📌 Visão Geral do Projeto
Este documento define as diretrizes, estrutura, design e lógica de dados para a criação de uma aplicação web interativa (Web Dashboard / Canvas) baseada nos dados financeiros do usuário. 

O objetivo final é disponibilizar uma interface moderna, responsiva e pronta para ser hospedada em repositórios (GitHub Pages, Vercel, Netlify) ou executada como uma aplicação web interativa.

---

## 🎨 Design System e Layout (UI/UX)
- **Tema Visual**: Clean Dark/Light Mode com acentos profissionais (Muted Navy, Crimson Red para alertas, Soft Green para lucros/saldos positivos).
- **Layout Grid**:
  - **Header Bar**: Seleção de Mês/Ano de referência (default: `08/2026`) + Filtro Global (`Todos`, `Apenas Receitas`, `Apenas Despesas`).
  - **Top Row (KPI Cards)**:
    - Renda Total (`R$ 1.191,70`)
    - Despesas Totais (`R$ 1.664,09`)
    - Balanço Líquido (`-R$ 472,39` - Destaque em vermelho alerta)
    - Investimentos & Caixa (`R$ 86,70`)
  - **Main Canvas Section (2 Colunas)**:
    - **Coluna Esquerda**: Gráfico Interativo de Alocação de Recursos (Donut Chart / Chart.js ou Recharts).
    - **Coluna Direita**: Lista de Principais Categorias + Proporção de Comprometimento da Renda.
  - **Bottom Section**:
    - **Diagnóstico de Problemas & Insights**: Cards expansíveis destacando gargalos (Cartões de Crédito e Parcelas de Terceiros).
    - **Simulador de Previsão Temporal**: Gráfico de Barras / Linha interativo mostrando a evolução do saldo de `08/2026` até `06/2027`.

---

## ⚙️ Estrutura de Dados e Lógica (Data Schema)

### JSON Data Object Model
```json
{
  "referencia": "08/2026",
  "receitas": [
    { "id": 1, "categoria": "Renda Fixa", "descricao": "Salário", "valor": 1020.00 },
    { "id": 2, "categoria": "Renda Extra", "descricao": "Dinheiro Mensal", "valor": 171.70 }
  ],
  "despesas": [
    { "id": 1, "categoria": "Cartão", "descricao": "Cartão Inter", "valor": 576.07, "parcelasRestantes": null },
    { "id": 2, "categoria": "Cartão", "descricao": "Cartão Nubank", "valor": 397.89, "parcelasRestantes": 10 },
    { "id": 3, "categoria": "Educação", "descricao": "Faculdade", "valor": 190.79, "parcelasRestantes": null },
    { "id": 4, "categoria": "Mãe / Família", "descricao": "Notebook (Mãe)", "valor": 354.90, "parcelasRestantes": 6 },
    { "id": 5, "categoria": "Mãe / Família", "descricao": "Celular (Mãe)", "valor": 144.44, "parcelasRestantes": 6 }
  ],
  "ativos": [
    { "descricao": "Bitcoin", "valor": 18.05 },
    { "descricao": "Caixa Geral", "valor": 43.65 },
    { "descricao": "Reserva A+", "valor": 25.00 }
  ],
  "metasReservas": [
    { "descricao": "Viagem Salinas", "valor": 112.06 },
    { "descricao": "Viagem Mintag", "valor": 100.00 },
    { "descricao": "Passe / Transporte", "valor": 100.00 }
  ]
}
```

---

## 📊 Regras de Negócio e Funcionalidades Requeridas

### 1. Filtro Dinâmico (Receitas vs Despesas)
- Ao selecionar **"Apenas Receitas"**, os cards e gráficos filtram e destacam apenas fontes de renda (`R$ 1.191,70`).
- Ao selecionar **"Apenas Despesas"**, o gráfico retrata detalhadamente a divisão entre Cartões (81.7%), Gastos Familiares (41.9%) e Faculdade.

### 2. Onde Está o Dinheiro (Gráfico de Alocação)
- Componente de gráfico circular/donut.
- Exibir porcentagens em relação à Renda Total:
  - Cartões: **81.7%**
  - Gastos Família (Notebook + Celular): **41.9%**
  - Faculdade: **16.0%**
  - Ativos/Caixa: **7.3%**

### 3. Módulo de Insights e Diagnóstico de Problemas
A IA/Web App deve renderizar cards interativos com alertas e soluções:
- 🔴 **Alerta Crítico**: Déficit mensal de `R$ 472,39`.
- ⚠️ **Alerta de Risco**: Cartões comprometem mais de 80% do faturamento.
- 💡 **Plano de Ação Sugerido**:
  1. Congelar novos parcelamentos.
  2. Repassar custo do celular (`R$ 144,44`) para ajustar o orçamento imediato.
  3. Pausar metas secundárias até que o balanço seja positivo.

### 4. Simulador Temporal (Previsão de Saldo 6-10 Meses)
- Exibir a curva de recuperação financeira conforme as parcelas expiram:
  - **08/2026 - 12/2026**: Déficit mantido em `-R$ 472,39`.
  - **01/2027**: Fim das parcelas do Notebook e Celular ➔ Saldo torna-se **+R$ 26,95**.
  - **06/2027**: Fim das parcelas do Nubank ➔ Saldo disponível salta para **+R$ 424,84**.

---

## 🛠️ Tecnologias Recomendadas para Implementação no Repositório
- **HTML5 / CSS3 / JavaScript (Vanilla / ES6)** ou **React / Vue / Tailwind CSS**.
- **Bibliotecas de Charting**: Chart.js, ApexCharts ou Recharts.
- **Hospedagem / Deployment**: GitHub Pages (via `index.html` estático ou build automatizado).
