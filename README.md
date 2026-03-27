# 📊 MOVE — Business Intelligence Platform
### Python · Streamlit · Pandas · SQL | Portfolio Project

> **Stack:** Python · Streamlit · Pandas · SQL  
> **Type:** Full BI Platform built for a real restaurant client (anonymised)  
> **Industry:** Food & Beverage · Restauração  
> **Author:** Suzanne Freire · Data Analyst  
> **Status:** ✅ Complete — v2.0 · 7 modules

---

## 🧭 Project Overview

MOVE is a full Business Intelligence platform built from scratch for a multi-unit restaurant operation. It consolidates operational and financial data across two business units into a single web-based interface, replacing manual Excel-based processes with automated dashboards, KPI monitoring, and real-time alerts.

The platform covers the full financial and operational cycle of a restaurant: from ingredient-level cost control to P&L reporting, supplier management, and cash flow analysis.

> **Note:** This project was developed for a real client in the food & beverage sector. All company names, product names, supplier names, and financial values have been anonymised for portfolio publication. The business logic, architecture, and code are fully preserved.

---

## 🗂️ Modules

### 1. 📊 Dashboard Executivo
*Executive overview — single-screen business health summary*

**KPIs displayed:**
| Metric | Description |
|--------|-------------|
| Receita Total | Total revenue across all business units |
| Food Cost % | Cost of goods as % of revenue (target: <35%) |
| Labor Cost % | Labour costs as % of revenue (target: <35%) |
| Prime Cost % | Food + Labour combined (target: <65%) |
| Lucro Líquido | Net profit in €  |
| Break-Even | Monthly break-even point with margin indicator |

**Visuals:** Revenue trend line with moving average · Cost composition donut chart · Alerts & Insights panel

---

### 2. 📋 Análise de Custos
*Detailed cost breakdown — Food Cost, Labor Cost, Prime Cost*

**Sub-tabs:** Resumo · Food Cost · Labor Cost · Histórico

**Features:**
- KPI cards with colour-coded status (Excelente / Atenção / Crítico)
- Full cost summary table with targets and actuals
- Historical trend analysis

---

### 3. 📦 Estoque
*Inventory control with automated stock alerts*

**Sub-tabs:** Bebidas · Carnes · Análise

**Features:**
- Real-time stock status per product and business unit (Norte / Sul)
- Automatic classification: OK · Baixo · Crítico
- Alert counters for critical and attention-level items
- Multi-category inventory: Carnes, Padaria, Lacticínios, Vegetais, Bebidas

---

### 4. 💹 CMV
*Custo de Mercadoria Vendida — product-level margin analysis*

**Sub-tabs:** Visão Geral · Análise ABC

**Features:**
- Per-product CMV calculation: selling price, production cost, CMV %, units sold
- Automated status flags: OK · REVISAR_PREÇO · SEM_DADOS
- ABC analysis for product prioritisation

---

### 5. 📄 DRE
*Demonstração de Resultados — full P&L statement*

**Structure follows standard accounting hierarchy:**
- Receita Operacional Bruta
- Deduções de Receita Bruta
- Receita Líquida
- Custo Direto de Vendas (CMV)
- Lucro Bruto
- Despesas Operacionais e Administrativas
- Resultado Líquido

**KPIs:** Receita Bruta · Custos · Despesas · Resultado final

---

### 6. 🚚 Fornecedores
*Supplier management and purchase tracking*

**Sub-tabs:** Cadastro · Nova Compra · Histórico

**Features:**
- Supplier registry with contact, category, delivery frequency
- Active/inactive supplier tracking
- Purchase history log

---

### 7. 💰 Financeiro
*Cash flow and fixed cost management*

**Sub-tabs:** Resumo Financeiro · Fluxo de Caixa

**KPIs:** Receitas · Despesas · Saldo

**Features:**
- Monthly fixed cost breakdown: Salários, Pró-labore, Segurança Social, Aluguel, Energia, Contabilidade, etc.
- Cash flow timeline

---

### ⚙️ Configurações
*Platform setup — business info, KPI targets, fixed costs*

**Sub-tabs:** Negócio · Metas · Custos Fixos

**Features:**
- Business name, currency, type configuration
- Multi-unit setup (Norte / Sul business units)
- Configurable KPI targets per module

---

## 🏗️ Architecture

```
move/
│
├── app.py                    ← Main Streamlit entry point
├── requirements.txt          ← Python dependencies
│
├── pages/
│   ├── dashboard.py          ← Executive dashboard
│   ├── analise_custos.py     ← Cost analysis
│   ├── estoque.py            ← Inventory management
│   ├── cmv.py                ← CMV & margin analysis
│   ├── dre.py                ← P&L statement
│   ├── fornecedores.py       ← Supplier management
│   ├── financeiro.py         ← Cash flow & financials
│   └── configuracoes.py      ← Platform settings
│
├── data/                     ← Anonymised sample data
└── utils/                    ← Shared helper functions
```

---

## 💡 Key Technical Highlights

- **Multi-unit architecture** — all modules filter by business unit (Norte / Sul) via sidebar
- **Automated KPI classification** — colour-coded status (Excelente / Atenção / Crítico) based on configurable targets
- **DRE generated dynamically** — P&L built from raw transaction data, not manual input
- **Stock alert system** — automatic flagging of products below minimum levels
- **CMV engine** — per-product margin calculation crossing sales data with ingredient costs
- **Break-even calculator** — dynamic computation based on fixed cost configuration

---

## 🛠️ How to Run

```bash
# 1. Clone the repository
git clone https://github.com/suzannefreire/move-bi-platform.git
cd move-bi-platform

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the platform
streamlit run app.py
```

The platform will open at `http://localhost:8501`

---

## 📸 Screenshots

| Module | Preview |
|--------|---------|
| Dashboard Executivo | ![Dashboard](screenshots/dashboard.png) |
| Análise de Custos | ![Custos](screenshots/analise_custos.png) |
| Estoque | ![Estoque](screenshots/estoque.png) |
| CMV | ![CMV](screenshots/cmv.png) |
| DRE | ![DRE](screenshots/dre.png) |
| Fornecedores | ![Fornecedores](screenshots/fornecedores.png) |
| Financeiro | ![Financeiro](screenshots/financeiro.png) |

---

## 🎯 Business Impact

- Replaced fully manual Excel-based financial control for a 2-unit restaurant operation
- Automated Food Cost, Labor Cost and Prime Cost monitoring with real-time alerts
- Enabled weekly P&L visibility that previously required external accountant input
- Centralised supplier management and purchase history in a single platform

---

*Project by Suzanne Freire | [LinkedIn](https://linkedin.com) | [GitHub](https://github.com)*
