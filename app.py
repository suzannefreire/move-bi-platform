# ==================== MOVE BUSINESS PLATFORM - VERSÃO FINAL ====================
# Plataforma de Gestão Empresarial com KPIs Profissionais
# Inclui: Prime Cost, Food Cost %, Labor Cost %, Break-Even, Alertas Inteligentes
# ================================================================================

from __future__ import annotations
import os
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# -------------------- PAGE CONFIG --------------------
st.set_page_config(
    page_title="MOVE",
    page_icon="▶",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------- CONFIG --------------------
try:
    from config import CONFIG, obter_termo, modulo_ativo, obter_unidades_ativas, obter_canais_ativos
except:
    CONFIG = {
        "nome_empresa": "Burger House",
        "tipo_negocio": "restauracao",
        "icone": "🔥",
        "simbolo_moeda": "€",
        "modulos": {
            "dashboard": True, "financeiro": True, "inventario": True,
            "compras": True, "fornecedores": True, "cmv": True,
            "dre": True, "previsoes": True, "configuracoes": True,
            "fichas_tecnicas": True, "metas": True,
        },
        "termos": {"unidade": "Loja", "cliente": "Cliente", "produto": "Produto", "venda": "Venda"},
        "unidades": [
            {"id": 1, "nome": "Norte", "ativa": True},
            {"id": 2, "nome": "Sul", "ativa": True},
        ],
        "canais_venda": [
            {"id": "loja", "nome": "Sala", "ativo": True, "coluna_csv": "vendas_sala"},
            {"id": "uber", "nome": "Uber Eats", "ativo": True, "coluna_csv": "entregas_uber"},
            {"id": "glovo", "nome": "Glovo", "ativo": True, "coluna_csv": "entregas_glovo"},
            {"id": "bolt", "nome": "Bolt", "ativo": True, "coluna_csv": "entregas_bolt"},
        ],
        # Metas padrão para KPIs
        "metas": {
            "food_cost_max": 35,  # %
            "labor_cost_max": 35,  # %
            "prime_cost_max": 65,  # %
            "margem_bruta_min": 60,  # %
            "margem_liquida_min": 5,  # %
        },
        # Custos fixos mensais (para break-even)
        "custos_fixos_mensais": {
            "aluguel": 3500,
            "energia": 800,
            "agua": 200,
            "internet": 80,
            "seguros": 300,
            "contabilidade": 250,
            "outros": 500,
        },
    }
    def obter_termo(chave, maiuscula=False):
        termo = CONFIG["termos"].get(chave, chave)
        return termo.capitalize() if maiuscula else termo
    def modulo_ativo(modulo):
        return CONFIG["modulos"].get(modulo, False)
    def obter_unidades_ativas():
        return [u for u in CONFIG.get("unidades", []) if u.get("ativa", True)]
    def obter_canais_ativos():
        return [c for c in CONFIG.get("canais_venda", []) if c.get("ativo", True)]

# -------------------- CORES --------------------
CORES = {
    "primaria": "#1E3A5F",
    "secundaria": "#64748B",
    "destaque": "#6366F1",
    "fundo": "#F8FAFC",
    "sidebar": "#0B1220",
    "card": "#FFFFFF",
    "texto": "#0F172A",
    "texto_claro": "#64748B",
    "linha": "#E5E7EB",
    "sucesso": "#059669",
    "alerta": "#D97706",
    "erro": "#DC2626",
    "dre_header": "#1E3A5F",
    "dre_subtotal": "#E8F4FD",
    "gauge_ok": "#10B981",
    "gauge_warning": "#F59E0B",
    "gauge_danger": "#EF4444",
}

# -------------------- LOGIN --------------------
def _do_login() -> bool:
    if "auth_ok" not in st.session_state:
        st.session_state.auth_ok = False
    if st.session_state.auth_ok:
        return True
    
    try:
        from auth import Autenticacao
        auth = Autenticacao()
        ok = auth.mostrar_tela_login()
        if ok:
            st.session_state["_auth_obj"] = auth
            return True
        return False
    except:
        col1, col2, col3 = st.columns([1,2,1])
        with col2:
            st.markdown("<div style='text-align:center;padding:2rem 0;'><h1>MOVE</h1><p style='color:#64748B;'>Business Platform</p></div>", unsafe_allow_html=True)
            with st.form("login"):
                u = st.text_input("Usuário")
                p = st.text_input("Senha", type="password")
                if st.form_submit_button("Entrar", use_container_width=True):
                    if u == "admin" and p == "admin":
                        st.session_state.auth_ok = True
                        st.session_state.usuario_nome = "Administrador"
                        st.rerun()
                    else:
                        st.error("Credenciais inválidas")
            st.caption("Credenciais: admin / admin")
        return False

if not _do_login():
    st.stop()

# -------------------- FUNÇÕES DE DADOS --------------------
@st.cache_data
def carregar_vendas():
    try:
        df = pd.read_csv("vendas_diarias.csv")
        df["data"] = pd.to_datetime(df["data"])
        return df
    except:
        return None

@st.cache_data
def carregar_estoque():
    try:
        return pd.read_csv("estoque_consolidado.csv")
    except:
        return pd.DataFrame(columns=["Produto", "Loja", "Quantidade", "Status"])

@st.cache_data
def carregar_carne():
    try:
        return pd.read_csv("metricas_carne.csv")
    except:
        return None

@st.cache_data
def carregar_cmv():
    try:
        return pd.read_csv("analise_cmv_precos_fase1.csv")
    except:
        return pd.DataFrame()

@st.cache_data
def carregar_dre_base():
    try:
        return pd.read_csv("dre_hierarquico_janeiro_2025.csv")
    except:
        return pd.DataFrame()

@st.cache_data
def carregar_fornecedores():
    try:
        return pd.read_csv("fornecedores.csv")
    except:
        return pd.DataFrame(columns=["nome", "contato", "categoria", "ativo"])

@st.cache_data
def carregar_custos_fixos():
    try:
        return pd.read_csv("custos_fixos.csv")
    except:
        # Retorna custos fixos do config
        custos = CONFIG.get("custos_fixos_mensais", {})
        return pd.DataFrame([{"categoria": k, "valor": v} for k, v in custos.items()])

@st.cache_data
def carregar_folha_salarial():
    try:
        return pd.read_csv("folha_salarial.csv")
    except:
        return pd.DataFrame()

def carregar_compras():
    try:
        return pd.read_csv("compras_historico.csv")
    except:
        return pd.DataFrame()

# Carregar dados
df_vendas = carregar_vendas()
df_estoque = carregar_estoque()
df_carne = carregar_carne()
df_cmv_base = carregar_cmv()
df_dre_base = carregar_dre_base()
df_fornecedores = carregar_fornecedores()
df_custos_fixos = carregar_custos_fixos()
df_folha = carregar_folha_salarial()

# -------------------- FUNÇÕES DE KPIs --------------------
def calcular_kpis_periodo(df_vendas, df_compras, df_folha, df_custos_fixos, loja="Todas", dt_inicio=None, dt_fim=None) -> Dict:
    """Calcula todos os KPIs principais do negócio"""
    
    kpis = {
        "receita_total": 0,
        "total_pedidos": 0,
        "ticket_medio": 0,
        "food_cost": 0,
        "food_cost_pct": 0,
        "labor_cost": 0,
        "labor_cost_pct": 0,
        "prime_cost": 0,
        "prime_cost_pct": 0,
        "custos_fixos": 0,
        "lucro_bruto": 0,
        "lucro_bruto_pct": 0,
        "lucro_liquido": 0,
        "lucro_liquido_pct": 0,
        "break_even": 0,
        "margem_seguranca": 0,
        "margem_seguranca_pct": 0,
    }
    
    # Filtrar vendas
    if df_vendas is not None and len(df_vendas) > 0:
        df_v = df_vendas.copy()
        
        if dt_inicio and dt_fim:
            df_v = df_v[(df_v["data"] >= pd.to_datetime(dt_inicio)) & (df_v["data"] <= pd.to_datetime(dt_fim))]
        
        if loja != "Todas":
            if "loja" in df_v.columns:
                df_v = df_v[df_v["loja"] == loja]
            elif "Loja" in df_v.columns:
                df_v = df_v[df_v["Loja"] == loja]
        
        kpis["receita_total"] = df_v["faturacao_bruta"].sum() if "faturacao_bruta" in df_v.columns else 0
        kpis["total_pedidos"] = df_v["total_pedidos"].sum() if "total_pedidos" in df_v.columns else 0
        kpis["ticket_medio"] = kpis["receita_total"] / kpis["total_pedidos"] if kpis["total_pedidos"] > 0 else 0
    
    # Food Cost (compras de alimentos)
    if df_compras is not None and len(df_compras) > 0:
        df_c = df_compras.copy()
        
        if dt_inicio and dt_fim:
            if "data" in df_c.columns:
                df_c["data"] = pd.to_datetime(df_c["data"])
                df_c = df_c[(df_c["data"] >= pd.to_datetime(dt_inicio)) & (df_c["data"] <= pd.to_datetime(dt_fim))]
        
        if loja != "Todas" and "loja" in df_c.columns:
            df_c = df_c[df_c["loja"] == loja]
        
        kpis["food_cost"] = df_c["valor_com_iva"].sum() if "valor_com_iva" in df_c.columns else df_c["valor_item"].sum() if "valor_item" in df_c.columns else 0
    
    kpis["food_cost_pct"] = (kpis["food_cost"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    # Labor Cost (folha salarial)
    if df_folha is not None and len(df_folha) > 0:
        df_l = df_folha.copy()
        if loja != "Todas" and "loja" in df_l.columns:
            df_l = df_l[df_l["loja"] == loja]
        salario_mensal = df_l["valor"].sum() if "valor" in df_l.columns else 0
        if dt_inicio and dt_fim:
            dias = (pd.Timestamp(str(dt_fim)) - pd.Timestamp(str(dt_inicio))).days
            meses = max(1, round(dias / 30))
        else:
            meses = 1
        kpis["labor_cost"] = salario_mensal * meses
    else:
        kpis["labor_cost"] = kpis["receita_total"] * 0.30
    
    kpis["labor_cost_pct"] = (kpis["labor_cost"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    # Prime Cost
    kpis["prime_cost"] = kpis["food_cost"] + kpis["labor_cost"]
    kpis["prime_cost_pct"] = (kpis["prime_cost"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    # Custos Fixos
    if df_custos_fixos is not None and len(df_custos_fixos) > 0:
        custo_mensal = df_custos_fixos["valor"].sum() if "valor" in df_custos_fixos.columns else sum(CONFIG.get("custos_fixos_mensais", {}).values())
        if dt_inicio and dt_fim:
            dias = (pd.Timestamp(str(dt_fim)) - pd.Timestamp(str(dt_inicio))).days
            meses = max(1, round(dias / 30))
        else:
            meses = 1
        kpis["custos_fixos"] = custo_mensal * meses
    
    # Lucro Bruto
    kpis["lucro_bruto"] = kpis["receita_total"] - kpis["food_cost"]
    kpis["lucro_bruto_pct"] = (kpis["lucro_bruto"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    # Lucro Líquido
    kpis["lucro_liquido"] = kpis["receita_total"] - kpis["prime_cost"] - kpis["custos_fixos"]
    kpis["lucro_liquido_pct"] = (kpis["lucro_liquido"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    # Break-Even Point
    margem_contribuicao = 1 - (kpis["food_cost_pct"] / 100) if kpis["food_cost_pct"] < 100 else 0.5
    kpis["break_even"] = (kpis["custos_fixos"] + kpis["labor_cost"]) / margem_contribuicao if margem_contribuicao > 0 else 0
    
    # Margem de Segurança
    kpis["margem_seguranca"] = kpis["receita_total"] - kpis["break_even"]
    kpis["margem_seguranca_pct"] = (kpis["margem_seguranca"] / kpis["receita_total"] * 100) if kpis["receita_total"] > 0 else 0
    
    return kpis

def gerar_alertas(kpis: Dict) -> List[Dict]:
    """Gera alertas baseados nos KPIs"""
    alertas = []
    metas = CONFIG.get("metas", {})
    
    # Food Cost
    if kpis["food_cost_pct"] > metas.get("food_cost_max", 35):
        alertas.append({
            "tipo": "erro",
            "icone": "🔴",
            "mensagem": f"Food Cost em {kpis['food_cost_pct']:.1f}% (meta: <{metas.get('food_cost_max', 35)}%)",
            "acao": "Revisar preços de compra e porções"
        })
    elif kpis["food_cost_pct"] > metas.get("food_cost_max", 35) - 5:
        alertas.append({
            "tipo": "alerta",
            "icone": "⚠️",
            "mensagem": f"Food Cost em {kpis['food_cost_pct']:.1f}% aproximando do limite",
            "acao": "Monitorar compras"
        })
    
    # Labor Cost
    if kpis["labor_cost_pct"] > metas.get("labor_cost_max", 35):
        alertas.append({
            "tipo": "erro",
            "icone": "🔴",
            "mensagem": f"Labor Cost em {kpis['labor_cost_pct']:.1f}% (meta: <{metas.get('labor_cost_max', 35)}%)",
            "acao": "Otimizar escalas de trabalho"
        })
    
    # Prime Cost
    if kpis["prime_cost_pct"] > metas.get("prime_cost_max", 65):
        alertas.append({
            "tipo": "erro",
            "icone": "🔴",
            "mensagem": f"Prime Cost em {kpis['prime_cost_pct']:.1f}% (meta: <{metas.get('prime_cost_max', 65)}%)",
            "acao": "Urgente: revisar food cost e labor cost"
        })
    elif kpis["prime_cost_pct"] <= metas.get("prime_cost_max", 65):
        alertas.append({
            "tipo": "sucesso",
            "icone": "✅",
            "mensagem": f"Prime Cost em {kpis['prime_cost_pct']:.1f}% dentro da meta",
            "acao": None
        })
    
    # Break-Even
    if kpis["margem_seguranca"] < 0:
        alertas.append({
            "tipo": "erro",
            "icone": "🚨",
            "mensagem": f"Receita abaixo do break-even! Faltam €{abs(kpis['margem_seguranca']):,.0f}",
            "acao": "Aumentar vendas ou reduzir custos urgentemente"
        })
    elif kpis["margem_seguranca_pct"] < 10:
        alertas.append({
            "tipo": "alerta",
            "icone": "⚠️",
            "mensagem": f"Margem de segurança baixa ({kpis['margem_seguranca_pct']:.1f}%)",
            "acao": "Buscar aumentar vendas"
        })
    
    # Lucro Líquido
    if kpis["lucro_liquido_pct"] < metas.get("margem_liquida_min", 5):
        alertas.append({
            "tipo": "alerta",
            "icone": "⚠️",
            "mensagem": f"Margem líquida de {kpis['lucro_liquido_pct']:.1f}% abaixo do ideal (>{metas.get('margem_liquida_min', 5)}%)",
            "acao": "Revisar estrutura de custos"
        })
    
    return alertas

def calcular_crescimento(atual, anterior):
    if anterior == 0:
        return 0
    return ((atual - anterior) / anterior) * 100

# -------------------- FUNÇÕES DE INTEGRAÇÃO --------------------
def salvar_compra(compra_data):
    arquivo = "compras_historico.csv"
    try:
        df = pd.read_csv(arquivo)
    except:
        df = pd.DataFrame()
    nova = pd.DataFrame([compra_data])
    df = pd.concat([df, nova], ignore_index=True)
    df.to_csv(arquivo, index=False)
    return True

def atualizar_estoque(item, quantidade, loja):
    arquivo = "estoque_consolidado.csv"
    try:
        df = pd.read_csv(arquivo)
    except:
        df = pd.DataFrame(columns=["Produto", "Loja", "Quantidade", "Status"])
    
    mask = (df["Produto"].str.lower() == item.lower()) & (df["Loja"] == loja)
    if mask.any():
        df.loc[mask, "Quantidade"] = df.loc[mask, "Quantidade"] + quantidade
    else:
        novo = pd.DataFrame([{"Produto": item, "Loja": loja, "Quantidade": quantidade, "Status": "OK"}])
        df = pd.concat([df, novo], ignore_index=True)
    
    df.to_csv(arquivo, index=False)
    carregar_estoque.clear()
    return True

def calcular_dre_com_compras(df_dre_original, df_compras, loja_filtro="Todas"):
    estrutura_dre = [
        {"codigo": "1", "conta": "Receita Operacional Bruta", "tipo": "header", "nivel": 1},
        {"codigo": "1.1", "conta": "Venda de Produtos", "tipo": "item", "nivel": 2},
        {"codigo": "1.2", "conta": "Venda de Mercadorias", "tipo": "item", "nivel": 2},
        {"codigo": "1.3", "conta": "Prestação de Serviços", "tipo": "item", "nivel": 2},
        {"codigo": "2", "conta": "Deduções de Receita Bruta (-)", "tipo": "header", "nivel": 1},
        {"codigo": "2.1", "conta": "Devoluções de Venda", "tipo": "item", "nivel": 2},
        {"codigo": "2.2", "conta": "Descontos", "tipo": "item", "nivel": 2},
        {"codigo": "2.3", "conta": "Impostos sobre Vendas", "tipo": "item", "nivel": 2},
        {"codigo": "3", "conta": "Receita Líquida (=)", "tipo": "subtotal", "nivel": 1},
        {"codigo": "4", "conta": "Custo Direto de Vendas (-)", "tipo": "header", "nivel": 1},
        {"codigo": "4.1", "conta": "CMV - Custo das Mercadorias Vendidas", "tipo": "item", "nivel": 2},
        {"codigo": "4.2", "conta": "Compras de Mercadorias", "tipo": "item", "nivel": 2},
        {"codigo": "5", "conta": "Resultado/Lucro Bruto (=)", "tipo": "subtotal", "nivel": 1},
        {"codigo": "6", "conta": "Despesas Operacionais e Administrativas (-)", "tipo": "header", "nivel": 1},
        {"codigo": "6.1", "conta": "Salários e Encargos", "tipo": "item", "nivel": 2},
        {"codigo": "6.2", "conta": "Aluguel", "tipo": "item", "nivel": 2},
        {"codigo": "6.3", "conta": "Energia e Água", "tipo": "item", "nivel": 2},
        {"codigo": "6.4", "conta": "Marketing e Publicidade", "tipo": "item", "nivel": 2},
        {"codigo": "6.5", "conta": "Outras Despesas", "tipo": "item", "nivel": 2},
        {"codigo": "7", "conta": "Resultado Operacional (=)", "tipo": "subtotal", "nivel": 1},
        {"codigo": "8", "conta": "Resultado Financeiro", "tipo": "header", "nivel": 1},
        {"codigo": "8.1", "conta": "Receitas Financeiras", "tipo": "item", "nivel": 2},
        {"codigo": "8.2", "conta": "Despesas Financeiras", "tipo": "item", "nivel": 2},
        {"codigo": "9", "conta": "Resultado Líquido do Período (=)", "tipo": "resultado", "nivel": 1},
    ]
    
    df_dre = pd.DataFrame(estrutura_dre)
    df_dre["valor"] = 0.0
    
    if df_dre_original is not None and len(df_dre_original) > 0:
        df_orig = df_dre_original.copy()
        if loja_filtro != "Todas" and "loja" in df_orig.columns:
            df_orig = df_orig[df_orig["loja"] == loja_filtro]
        
        if "valor_realizado" in df_orig.columns and "categoria" in df_orig.columns:
            for idx, row in df_orig.iterrows():
                cat = str(row.get("categoria", "")).lower()
                valor = float(row.get("valor_realizado", 0))
                
                if "receita" in cat and "venda" in cat:
                    df_dre.loc[df_dre["codigo"] == "1.1", "valor"] += valor
                elif "deducao" in cat or "desconto" in cat:
                    df_dre.loc[df_dre["codigo"] == "2.2", "valor"] += abs(valor)
                elif "imposto" in cat:
                    df_dre.loc[df_dre["codigo"] == "2.3", "valor"] += abs(valor)
                elif "cmv" in cat or "custo" in cat:
                    df_dre.loc[df_dre["codigo"] == "4.1", "valor"] += abs(valor)
                elif "salario" in cat or "pessoal" in cat:
                    df_dre.loc[df_dre["codigo"] == "6.1", "valor"] += abs(valor)
                elif "aluguel" in cat:
                    df_dre.loc[df_dre["codigo"] == "6.2", "valor"] += abs(valor)
                elif "energia" in cat or "agua" in cat:
                    df_dre.loc[df_dre["codigo"] == "6.3", "valor"] += abs(valor)
    
    if df_compras is not None and len(df_compras) > 0:
        df_comp = df_compras.copy()
        if loja_filtro != "Todas" and "loja" in df_comp.columns:
            df_comp = df_comp[df_comp["loja"] == loja_filtro]
        total_compras = df_comp["valor_com_iva"].sum() if "valor_com_iva" in df_comp.columns else df_comp["valor_item"].sum() if "valor_item" in df_comp.columns else 0
        df_dre.loc[df_dre["codigo"] == "4.2", "valor"] = total_compras
    
    receita_bruta = df_dre[df_dre["codigo"].str.startswith("1.")]["valor"].sum()
    df_dre.loc[df_dre["codigo"] == "1", "valor"] = receita_bruta
    
    deducoes = df_dre[df_dre["codigo"].str.startswith("2.")]["valor"].sum()
    df_dre.loc[df_dre["codigo"] == "2", "valor"] = deducoes
    
    receita_liquida = receita_bruta - deducoes
    df_dre.loc[df_dre["codigo"] == "3", "valor"] = receita_liquida
    
    custos_diretos = df_dre[df_dre["codigo"].str.startswith("4.")]["valor"].sum()
    df_dre.loc[df_dre["codigo"] == "4", "valor"] = custos_diretos
    
    lucro_bruto = receita_liquida - custos_diretos
    df_dre.loc[df_dre["codigo"] == "5", "valor"] = lucro_bruto
    
    despesas_op = df_dre[df_dre["codigo"].str.startswith("6.")]["valor"].sum()
    df_dre.loc[df_dre["codigo"] == "6", "valor"] = despesas_op
    
    resultado_op = lucro_bruto - despesas_op
    df_dre.loc[df_dre["codigo"] == "7", "valor"] = resultado_op
    
    rec_fin = df_dre.loc[df_dre["codigo"] == "8.1", "valor"].sum()
    desp_fin = df_dre.loc[df_dre["codigo"] == "8.2", "valor"].sum()
    resultado_fin = rec_fin - desp_fin
    df_dre.loc[df_dre["codigo"] == "8", "valor"] = resultado_fin
    
    resultado_liquido = resultado_op + resultado_fin
    df_dre.loc[df_dre["codigo"] == "9", "valor"] = resultado_liquido
    
    return df_dre

# -------------------- COMPONENTES UI --------------------
def criar_kpi(icone, label, valor, delta=None, delta_positivo=True, status=None):
    status_color = ""
    if status == "ok":
        status_color = f"border-left:4px solid {CORES['sucesso']};"
    elif status == "warning":
        status_color = f"border-left:4px solid {CORES['alerta']};"
    elif status == "danger":
        status_color = f"border-left:4px solid {CORES['erro']};"
    
    delta_html = ""
    if delta is not None:
        seta = "↑" if delta_positivo else "↓"
        cor = CORES["sucesso"] if delta_positivo else CORES["erro"]
        delta_html = f"<div style='font-size:0.75rem;color:{cor};margin-top:4px;'>{seta} {delta}</div>"
    
    html = f"<div style='background:{CORES['card']};border:1px solid {CORES['linha']};border-radius:12px;padding:1.25rem;{status_color}'><div style='display:flex;align-items:center;gap:12px;'><div style='width:44px;height:44px;background:#F3F4F6;border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:1.2rem;'>{icone}</div><div><div style='font-size:0.7rem;color:{CORES['texto_claro']};text-transform:uppercase;font-weight:600;'>{label}</div><div style='font-size:1.5rem;font-weight:700;color:{CORES['texto']};'>{valor}</div>{delta_html}</div></div></div>"
    st.markdown(html, unsafe_allow_html=True)

def criar_gauge(valor, meta_max, titulo, unidade="%"):
    """Cria um gauge visual para KPIs percentuais"""
    if valor <= meta_max * 0.85:
        cor = CORES["gauge_ok"]
        status = "Excelente"
    elif valor <= meta_max:
        cor = CORES["gauge_warning"]
        status = "Atenção"
    else:
        cor = CORES["gauge_danger"]
        status = "Crítico"
    
    pct = min(valor / meta_max * 100, 100) if meta_max > 0 else 0
    
    html = f"""
    <div style='background:{CORES["card"]};border:1px solid {CORES["linha"]};border-radius:12px;padding:1rem;text-align:center;'>
        <div style='font-size:0.75rem;color:{CORES["texto_claro"]};text-transform:uppercase;font-weight:600;margin-bottom:8px;'>{titulo}</div>
        <div style='font-size:2rem;font-weight:700;color:{cor};'>{valor:.1f}{unidade}</div>
        <div style='background:#E5E7EB;border-radius:4px;height:8px;margin:8px 0;overflow:hidden;'>
            <div style='background:{cor};height:100%;width:{pct}%;border-radius:4px;transition:width 0.3s;'></div>
        </div>
        <div style='font-size:0.7rem;color:{CORES["texto_claro"]};'>Meta: &lt;{meta_max}{unidade} | {status}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

def criar_alerta(alerta):
    cores = {
        "erro": {"bg": "#FEE2E2", "border": "#EF4444", "text": "#991B1B"},
        "alerta": {"bg": "#FEF3C7", "border": "#F59E0B", "text": "#92400E"},
        "sucesso": {"bg": "#D1FAE5", "border": "#10B981", "text": "#065F46"},
    }
    c = cores.get(alerta["tipo"], cores["alerta"])
    
    acao_html = f"<div style='font-size:0.75rem;margin-top:4px;'>💡 {alerta['acao']}</div>" if alerta.get("acao") else ""
    
    html = f"""
    <div style='background:{c["bg"]};border-left:4px solid {c["border"]};padding:0.75rem 1rem;border-radius:0 8px 8px 0;margin-bottom:8px;'>
        <div style='color:{c["text"]};font-weight:500;'>{alerta["icone"]} {alerta["mensagem"]}</div>
        {acao_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)

# -------------------- CSS --------------------
st.markdown(f"""
<style>
#MainMenu {{visibility:hidden;}}
footer {{visibility:hidden;}}
header {{opacity:0;pointer-events:none;height:0;}}

.main .block-container {{padding:1.5rem 2rem;max-width:100%;}}

section[data-testid="stSidebar"] {{background:{CORES["sidebar"]} !important;width:260px !important;}}
section[data-testid="stSidebar"] > div {{background:{CORES["sidebar"]} !important;}}
section[data-testid="stSidebar"] * {{color:#E5E7EB !important;}}
section[data-testid="stSidebar"] hr {{border-color:rgba(255,255,255,0.08) !important;}}

section[data-testid="stSidebar"] .stRadio > label {{display:none !important;}}
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label > div:first-child {{display:none !important;}}
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label {{padding:.7rem 1rem !important;border-radius:8px !important;color:#9CA3AF !important;font-weight:500 !important;}}
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label:hover {{background:rgba(255,255,255,.06) !important;color:#fff !important;}}
section[data-testid="stSidebar"] .stRadio [role="radiogroup"] > label[data-checked="true"] {{background:{CORES["destaque"]} !important;color:#fff !important;}}

.move-card {{background:{CORES["card"]};border:1px solid {CORES["linha"]};border-radius:12px;padding:1.5rem;margin-bottom:1rem;}}
.move-card-title {{font-weight:700;color:{CORES["texto"]};margin-bottom:1rem;}}

.page-header {{margin-bottom:1.5rem;padding-bottom:1rem;border-bottom:1px solid {CORES["linha"]};}}
.page-title {{font-size:1.5rem;font-weight:700;color:{CORES["texto"]};}}
.page-subtitle {{color:{CORES["texto_claro"]};font-size:0.875rem;}}

.stTabs [data-baseweb="tab-list"] {{gap:0;border-bottom:1px solid {CORES["linha"]};}}
.stTabs [data-baseweb="tab"] {{background:transparent;border:none;border-bottom:2px solid transparent;color:{CORES["texto_claro"]};font-weight:500;padding:0.75rem 1rem;}}
.stTabs [aria-selected="true"] {{background:transparent !important;color:{CORES["destaque"]} !important;border-bottom:2px solid {CORES["destaque"]} !important;}}

.sidebar-section {{font-size:.65rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:rgba(255,255,255,.45);padding:1rem 1rem .5rem 1rem;}}
</style>
""", unsafe_allow_html=True)

# -------------------- SIDEBAR --------------------
st.sidebar.markdown("<div style='padding:1.25rem 1rem;'><div style='font-size:1.5rem;font-weight:800;color:#fff;'>MOVE</div><div style='font-size:0.75rem;color:rgba(255,255,255,0.5);'>Business Platform</div></div>", unsafe_allow_html=True)
st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
st.sidebar.markdown(f"<div style='background:rgba(255,255,255,.05);border-radius:8px;padding:.75rem 1rem;margin:.5rem .75rem;'><div style='font-size:.6rem;font-weight:600;text-transform:uppercase;color:rgba(255,255,255,.5);'>Workspace</div><div style='font-size:.9rem;font-weight:600;color:#fff;margin-top:4px;'>{CONFIG.get('icone','')} {CONFIG.get('nome_empresa','Empresa')}</div></div>", unsafe_allow_html=True)
st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
st.sidebar.markdown("<div class='sidebar-section'>Menu</div>", unsafe_allow_html=True)

menu_items = ["📈 Dashboard", "📋 Análise de Custos", "🗂️ Estoque", "📊 CMV", "📄 DRE", "🚚 Fornecedores", "💹 Financeiro", "🔧 Configurações"]
pagina = st.sidebar.radio("nav", menu_items, label_visibility="collapsed")

st.sidebar.markdown("<hr/>", unsafe_allow_html=True)
usuario = st.session_state.get("usuario_nome", "Administrador")
st.sidebar.markdown(f"<div style='padding:0.5rem 1rem;font-size:0.85rem;'>👤 {usuario}</div>", unsafe_allow_html=True)

if st.sidebar.button("🚪 Sair", use_container_width=True):
    st.session_state.auth_ok = False
    st.rerun()

# -------------------- PÁGINAS --------------------
def page_header(title, subtitle):
    st.markdown(f"<div class='page-header'><div class='page-title'>{title}</div><div class='page-subtitle'>{subtitle}</div></div>", unsafe_allow_html=True)

# ==================== DASHBOARD ====================
if pagina == "📈 Dashboard":
    page_header("Dashboard Executivo", "Visão geral do desempenho do negócio")
    
    # Filtros
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_sel = st.sidebar.selectbox("Selecione a Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_dash")
    
    df_compras = carregar_compras()
    
    if df_vendas is not None and len(df_vendas) > 0:
        if "dt_ini" not in st.session_state:
            st.session_state.dt_ini = df_vendas["data"].min().date()
        if "dt_fim" not in st.session_state:
            st.session_state.dt_fim = df_vendas["data"].max().date()
        dt_ini = st.sidebar.date_input("Data Inicial", value=st.session_state.dt_ini, key="dt_ini_input")
        dt_fim = st.sidebar.date_input("Data Final", value=st.session_state.dt_fim, key="dt_fim_input")
        st.session_state.dt_ini = dt_ini
        st.session_state.dt_fim = dt_fim
        
        # Calcular KPIs
        kpis = calcular_kpis_periodo(df_vendas, df_compras, df_folha, df_custos_fixos, loja_sel, dt_ini, dt_fim)
        
        # Período anterior para comparação
        dias = (pd.to_datetime(dt_fim) - pd.to_datetime(dt_ini)).days
        dt_ini_ant = pd.to_datetime(dt_ini) - timedelta(days=dias)
        dt_fim_ant = pd.to_datetime(dt_ini) - timedelta(days=1)
        kpis_ant = calcular_kpis_periodo(df_vendas, df_compras, df_folha, df_custos_fixos, loja_sel, dt_ini_ant, dt_fim_ant)
        
        cresc_receita = calcular_crescimento(kpis["receita_total"], kpis_ant["receita_total"])
        cresc_lucro = calcular_crescimento(kpis["lucro_liquido"], kpis_ant["lucro_liquido"])
        
        simbolo = CONFIG.get("simbolo_moeda", "€")
        metas = CONFIG.get("metas", {})
        
        # Linha 1: KPIs principais
        st.markdown("### 📊 Indicadores Principais")
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            criar_kpi("💰", "Receita Total", f"{simbolo} {kpis['receita_total']:,.0f}", f"{abs(cresc_receita):.1f}%", cresc_receita >= 0)
        with c2:
            status = "ok" if kpis["food_cost_pct"] < metas.get("food_cost_max", 35) else "danger"
            criar_kpi("🍽️", "Food Cost", f"{kpis['food_cost_pct']:.1f}%", None, True, status)
        with c3:
            status = "ok" if kpis["labor_cost_pct"] < metas.get("labor_cost_max", 35) else "warning"
            criar_kpi("👥", "Labor Cost", f"{kpis['labor_cost_pct']:.1f}%", None, True, status)
        with c4:
            status = "ok" if kpis["prime_cost_pct"] < metas.get("prime_cost_max", 65) else "danger"
            criar_kpi("📊", "Prime Cost", f"{kpis['prime_cost_pct']:.1f}%", None, True, status)
        with c5:
            status = "ok" if kpis["lucro_liquido"] >= 0 else "danger"
            criar_kpi("💵", "Lucro Líquido", f"{simbolo} {kpis['lucro_liquido']:,.0f}", f"{abs(cresc_lucro):.1f}%", cresc_lucro >= 0, status)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Linha 2: Gauges de custos + Break-Even
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            criar_gauge(kpis["food_cost_pct"], metas.get("food_cost_max", 35), "Food Cost")
        with col2:
            criar_gauge(kpis["labor_cost_pct"], metas.get("labor_cost_max", 35), "Labor Cost")
        with col3:
            criar_gauge(kpis["prime_cost_pct"], metas.get("prime_cost_max", 65), "Prime Cost")
        with col4:
            # Break-Even visual
            be_pct = (kpis["receita_total"] / kpis["break_even"] * 100) if kpis["break_even"] > 0 else 100
            cor_be = CORES["gauge_ok"] if be_pct >= 100 else CORES["gauge_danger"]
            st.markdown(f"""
            <div style='background:{CORES["card"]};border:1px solid {CORES["linha"]};border-radius:12px;padding:1rem;text-align:center;'>
                <div style='font-size:0.75rem;color:{CORES["texto_claro"]};text-transform:uppercase;font-weight:600;margin-bottom:8px;'>Break-Even</div>
                <div style='font-size:1.5rem;font-weight:700;color:{cor_be};'>{simbolo} {kpis["break_even"]:,.0f}</div>
                <div style='font-size:0.85rem;color:{CORES["texto"]};margin:4px 0;'>Receita: {simbolo} {kpis["receita_total"]:,.0f}</div>
                <div style='font-size:0.75rem;color:{cor_be};'>{"✅ Acima do B.E." if kpis["margem_seguranca"] >= 0 else "❌ Abaixo do B.E."}</div>
                <div style='font-size:0.7rem;color:{CORES["texto_claro"]};margin-top:4px;'>Margem: {kpis["margem_seguranca_pct"]:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Linha 3: Gráficos
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("<div class='move-card'><div class='move-card-title'>📈 Evolução de Receitas</div>", unsafe_allow_html=True)
            df_filt = df_vendas[(df_vendas["data"] >= pd.to_datetime(dt_ini)) & (df_vendas["data"] <= pd.to_datetime(dt_fim))].copy()
            if loja_sel != "Todas":
                if "loja" in df_filt.columns:
                    df_filt = df_filt[df_filt["loja"] == loja_sel]
            
            df_g = df_filt.groupby("data", as_index=False).agg({"faturacao_bruta": "sum"})
            df_g["mm7"] = df_g["faturacao_bruta"].rolling(7, min_periods=1).mean()
            
            fig = go.Figure()
            fig.add_bar(x=df_g["data"], y=df_g["faturacao_bruta"], name="Receita", marker_color=CORES["secundaria"], opacity=0.85)
            fig.add_scatter(x=df_g["data"], y=df_g["mm7"], name="Tendência", mode="lines", line=dict(color=CORES["destaque"], width=3))
            fig.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0), plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor=CORES["linha"]), legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown("<div class='move-card'><div class='move-card-title'>🥧 Composição dos Custos</div>", unsafe_allow_html=True)
            dados_custos = {
                "Categoria": ["Food Cost", "Labor Cost", "Custos Fixos", "Lucro"],
                "Valor": [kpis["food_cost"], kpis["labor_cost"], kpis["custos_fixos"], max(kpis["lucro_liquido"], 0)]
            }
            df_custos = pd.DataFrame(dados_custos)
            fig2 = px.pie(df_custos, values="Valor", names="Categoria", hole=0.5, color_discrete_sequence=[CORES["erro"], CORES["alerta"], CORES["secundaria"], CORES["sucesso"]])
            fig2.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0))
            fig2.update_traces(textposition="inside", textinfo="percent+label")
            st.plotly_chart(fig2, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        # Linha 4: Alertas
        st.markdown("### 🔔 Alertas e Insights")
        alertas = gerar_alertas(kpis)
        if alertas:
            for alerta in alertas:
                criar_alerta(alerta)
        else:
            st.success("✅ Todos os indicadores dentro das metas!")
    
    else:
        st.warning("Dados de vendas não disponíveis")

# ==================== ANÁLISE DE CUSTOS ====================
elif pagina == "📋 Análise de Custos":
    page_header("Análise de Custos", "Detalhamento de Food Cost, Labor Cost e Prime Cost")
    
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_sel = st.sidebar.selectbox("Selecione a Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_custos")
    
    df_compras = carregar_compras()
    simbolo = CONFIG.get("simbolo_moeda", "€")
    metas = CONFIG.get("metas", {})
    
    if df_vendas is not None:
        dt_ini = st.session_state.get("dt_ini", df_vendas["data"].min().date())
        dt_fim = st.session_state.get("dt_fim", df_vendas["data"].max().date())
        
        kpis = calcular_kpis_periodo(df_vendas, df_compras, df_folha, df_custos_fixos, loja_sel, dt_ini, dt_fim)
        
        tab1, tab2, tab3, tab4 = st.tabs(["📊 Resumo", "🍽️ Food Cost", "👥 Labor Cost", "📈 Histórico"])
        
        with tab1:
            c1, c2, c3 = st.columns(3)
            with c1:
                criar_gauge(kpis["food_cost_pct"], metas.get("food_cost_max", 35), "Food Cost")
            with c2:
                criar_gauge(kpis["labor_cost_pct"], metas.get("labor_cost_max", 35), "Labor Cost")
            with c3:
                criar_gauge(kpis["prime_cost_pct"], metas.get("prime_cost_max", 65), "Prime Cost")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Tabela resumo
            st.markdown("<div class='move-card'><div class='move-card-title'>Resumo de Custos</div>", unsafe_allow_html=True)
            dados = [
                ["Receita Total", f"{simbolo} {kpis['receita_total']:,.2f}", "100%", "-"],
                ["Food Cost", f"{simbolo} {kpis['food_cost']:,.2f}", f"{kpis['food_cost_pct']:.1f}%", f"Meta: <{metas.get('food_cost_max', 35)}%"],
                ["Labor Cost", f"{simbolo} {kpis['labor_cost']:,.2f}", f"{kpis['labor_cost_pct']:.1f}%", f"Meta: <{metas.get('labor_cost_max', 35)}%"],
                ["Prime Cost", f"{simbolo} {kpis['prime_cost']:,.2f}", f"{kpis['prime_cost_pct']:.1f}%", f"Meta: <{metas.get('prime_cost_max', 65)}%"],
                ["Custos Fixos", f"{simbolo} {kpis['custos_fixos']:,.2f}", f"{(kpis['custos_fixos']/kpis['receita_total']*100) if kpis['receita_total'] > 0 else 0:.1f}%", "-"],
                ["Lucro Líquido", f"{simbolo} {kpis['lucro_liquido']:,.2f}", f"{kpis['lucro_liquido_pct']:.1f}%", f"Meta: >{metas.get('margem_liquida_min', 5)}%"],
            ]
            df_resumo = pd.DataFrame(dados, columns=["Item", "Valor", "% Receita", "Meta"])
            st.dataframe(df_resumo, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        with tab2:
            st.markdown("### 🍽️ Análise de Food Cost")
            
            if len(df_compras) > 0:
                df_c = df_compras.copy()
                if "data" in df_c.columns:
                    df_c["data"] = pd.to_datetime(df_c["data"])
                    df_c = df_c[(df_c["data"] >= pd.to_datetime(dt_ini)) & (df_c["data"] <= pd.to_datetime(dt_fim))]
                
                if loja_sel != "Todas" and "loja" in df_c.columns:
                    df_c = df_c[df_c["loja"] == loja_sel]
                
                # Por categoria
                if "categoria" in df_c.columns:
                    df_cat = df_c.groupby("categoria").agg({"valor_com_iva": "sum"}).reset_index()
                    df_cat.columns = ["Categoria", "Valor"]
                    df_cat = df_cat.sort_values("Valor", ascending=False)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("<div class='move-card'><div class='move-card-title'>Compras por Categoria</div>", unsafe_allow_html=True)
                        fig = px.bar(df_cat, x="Categoria", y="Valor", color="Categoria")
                        fig.update_layout(height=300, showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                        st.markdown("</div>", unsafe_allow_html=True)
                    
                    with col2:
                        st.markdown("<div class='move-card'><div class='move-card-title'>Distribuição</div>", unsafe_allow_html=True)
                        fig2 = px.pie(df_cat, values="Valor", names="Categoria", hole=0.5)
                        fig2.update_layout(height=300)
                        st.plotly_chart(fig2, use_container_width=True)
                        st.markdown("</div>", unsafe_allow_html=True)
                
                st.markdown("<div class='move-card'><div class='move-card-title'>Detalhamento de Compras</div>", unsafe_allow_html=True)
                st.dataframe(df_c, use_container_width=True, hide_index=True)
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.info("Nenhuma compra registrada no período")
        
        with tab3:
            st.markdown("### 👥 Análise de Labor Cost")
            
            if df_folha is not None and len(df_folha) > 0:
                st.dataframe(df_folha, use_container_width=True, hide_index=True)
            else:
                st.info("📝 Folha salarial não cadastrada. O sistema está usando estimativa de 30% da receita.")
                st.markdown("---")
                st.markdown("**Para cadastrar os custos de pessoal:**")
                st.markdown("Crie um arquivo `folha_salarial.csv` com as colunas: `funcionario`, `cargo`, `loja`, `valor`")
        
        with tab4:
            st.markdown("### 📈 Evolução Histórica")
            st.info("Histórico de Prime Cost ao longo do tempo será implementado na próxima versão")

# ==================== ESTOQUE ====================
elif pagina == "🗂️ Estoque":
    page_header("Estoque", "Controle de inventário e alertas")
    
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_est = st.sidebar.selectbox("Selecione a Loja", [u["nome"] for u in unidades], key="loja_est")
    
    tab1, tab2, tab3 = st.tabs(["🍺 Bebidas", "🥩 Carnes", "📊 Análise"])
    
    with tab1:
        df_est = carregar_estoque()
        if df_est is not None and len(df_est) > 0:
            df_d = df_est[df_est["Loja"] == loja_est].copy() if "Loja" in df_est.columns else df_est.copy()
            
            total = len(df_d)
            crit = (df_d["Status"].str.upper() == "CRITICO").sum() if "Status" in df_d.columns else 0
            att = (df_d["Status"].str.upper().isin(["ATENCAO", "URGENTE"])).sum() if "Status" in df_d.columns else 0
            
            c1, c2, c3 = st.columns(3)
            with c1:
                criar_kpi("📦", "Total Itens", str(total))
            with c2:
                criar_kpi("🔴", "Críticos", str(int(crit)), status="danger" if crit > 0 else None)
            with c3:
                criar_kpi("⚠️", "Atenção", str(int(att)), status="warning" if att > 0 else None)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Alertas de estoque
            if crit > 0:
                df_crit = df_d[df_d["Status"].str.upper() == "CRITICO"]
                for _, row in df_crit.iterrows():
                    criar_alerta({"tipo": "erro", "icone": "🔴", "mensagem": f"Estoque crítico: {row['Produto']} ({row['Quantidade']} unidades)", "acao": "Fazer pedido de reposição urgente"})
            
            st.dataframe(df_d, use_container_width=True, hide_index=True)
        else:
            st.info("Sem dados de estoque")
    
    with tab2:
        if df_carne is not None and len(df_carne) > 0:
            st.dataframe(df_carne, use_container_width=True, hide_index=True)
        else:
            st.info("Sem dados de carnes")
    
    with tab3:
        st.markdown("### 📊 Giro de Estoque")
        st.info("Análise de giro de estoque será implementada na próxima versão")

# ==================== CMV ====================
elif pagina == "📊 CMV":
    page_header("CMV", "Custo de Mercadoria Vendida e Margens")
    
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_cmv = st.sidebar.selectbox("Selecione a Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_cmv")
    
    df_cmv = df_cmv_base.copy() if df_cmv_base is not None else pd.DataFrame()
    
    if len(df_cmv) > 0:
        cats = ["Todas"] + (df_cmv["categoria"].dropna().unique().tolist() if "categoria" in df_cmv.columns else [])
        cat_sel = st.sidebar.selectbox("Categoria", cats, key="cat_cmv")
        
        df_f = df_cmv.copy()
        if loja_cmv != "Todas" and "loja" in df_f.columns:
            df_f = df_f[df_f["loja"] == loja_cmv]
        if cat_sel != "Todas" and "categoria" in df_f.columns:
            df_f = df_f[df_f["categoria"] == cat_sel]
        
        total = len(df_f)
        margem = df_f["margem_percentual"].mean() if "margem_percentual" in df_f.columns else 0
        
        tab1, tab2 = st.tabs(["📊 Visão Geral", "🏆 Análise ABC"])
        
        with tab1:
            c1, c2, c3 = st.columns(3)
            with c1:
                criar_kpi("🍔", "Produtos", str(total))
            with c2:
                status = "ok" if margem >= 60 else "warning" if margem >= 50 else "danger"
                criar_kpi("📊", "Margem Média", f"{margem:.1f}%", status=status)
            with c3:
                # Produtos com margem baixa
                baixa = (df_f["margem_percentual"] < 50).sum() if "margem_percentual" in df_f.columns else 0
                criar_kpi("⚠️", "Margem Baixa", str(int(baixa)), status="warning" if baixa > 0 else None)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(df_f, use_container_width=True, hide_index=True)
        
        with tab2:
            st.markdown("### 🏆 Análise ABC de Produtos")
            if "margem_percentual" in df_f.columns:
                df_abc = df_f.sort_values("margem_percentual", ascending=False).head(10)
                fig = px.bar(df_abc, x="produto" if "produto" in df_abc.columns else df_abc.index, y="margem_percentual", color="margem_percentual", color_continuous_scale=["red", "yellow", "green"])
                fig.update_layout(height=400, xaxis_title="Produto", yaxis_title="Margem (%)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Dados de margem não disponíveis")
    else:
        st.info("Dados de CMV não disponíveis")

# ==================== DRE ====================
elif pagina == "📄 DRE":
    page_header("DRE", "Demonstração de Resultados")
    
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_dre = st.sidebar.selectbox("Selecione a Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_dre")
    
    df_compras = carregar_compras()
    df_dre = calcular_dre_com_compras(df_dre_base, df_compras, loja_dre)
    
    simbolo = CONFIG.get("simbolo_moeda", "€")
    
    receita_total = df_dre[df_dre["codigo"] == "1"]["valor"].values[0] if len(df_dre[df_dre["codigo"] == "1"]) > 0 else 0
    custos_total = df_dre[df_dre["codigo"] == "4"]["valor"].values[0] if len(df_dre[df_dre["codigo"] == "4"]) > 0 else 0
    despesas_total = df_dre[df_dre["codigo"] == "6"]["valor"].values[0] if len(df_dre[df_dre["codigo"] == "6"]) > 0 else 0
    resultado = df_dre[df_dre["codigo"] == "9"]["valor"].values[0] if len(df_dre[df_dre["codigo"] == "9"]) > 0 else 0
    
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        criar_kpi("💵", "Receita Bruta", f"{simbolo} {receita_total:,.0f}")
    with c2:
        criar_kpi("📦", "Custos", f"{simbolo} {custos_total:,.0f}")
    with c3:
        criar_kpi("💸", "Despesas", f"{simbolo} {despesas_total:,.0f}")
    with c4:
        status = "ok" if resultado >= 0 else "danger"
        criar_kpi("📈" if resultado >= 0 else "📉", "Resultado", f"{simbolo} {resultado:,.0f}", status=status)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown("<div class='move-card'><div class='move-card-title'>Demonstração de Resultados do Exercício</div>", unsafe_allow_html=True)
    
    html_dre = "<table style='width:100%;border-collapse:collapse;font-size:0.9rem;'><thead><tr style='background:#F1F5F9;'><th style='text-align:left;padding:10px;width:10%;'>Código</th><th style='text-align:left;padding:10px;'>Conta</th><th style='text-align:right;padding:10px;width:20%;'>Valor</th></tr></thead><tbody>"
    
    for _, row in df_dre.iterrows():
        codigo = row["codigo"]
        conta = row["conta"]
        valor = row["valor"]
        tipo = row["tipo"]
        
        if tipo == "header":
            html_dre += f"<tr style='background:{CORES['dre_header']};color:white;font-weight:700;'><td style='padding:10px;'>{codigo}</td><td style='padding:10px;'>{conta}</td><td style='text-align:right;padding:10px;'>{simbolo} {valor:,.2f}</td></tr>"
        elif tipo == "subtotal":
            html_dre += f"<tr style='background:{CORES['dre_subtotal']};font-weight:600;'><td style='padding:10px;'>{codigo}</td><td style='padding:10px;'>{conta}</td><td style='text-align:right;padding:10px;'>{simbolo} {valor:,.2f}</td></tr>"
        elif tipo == "resultado":
            cor_res = CORES['sucesso'] if valor >= 0 else CORES['erro']
            html_dre += f"<tr style='background:{CORES['dre_header']};color:white;font-weight:700;'><td style='padding:10px;'>{codigo}</td><td style='padding:10px;'>{conta}</td><td style='text-align:right;padding:10px;color:{cor_res if valor < 0 else 'white'};'>{simbolo} {valor:,.2f}</td></tr>"
        else:
            html_dre += f"<tr style='border-bottom:1px solid #E5E7EB;'><td style='padding:8px 10px;color:{CORES['texto_claro']};'>{codigo}</td><td style='padding:8px 10px 8px 30px;'>{conta}</td><td style='text-align:right;padding:8px 10px;'>{simbolo} {valor:,.2f}</td></tr>"
    
    html_dre += "</tbody></table>"
    st.markdown(html_dre, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ==================== FORNECEDORES ====================
elif pagina == "🚚 Fornecedores":
    page_header("Fornecedores", "Gestão de compras e fornecedores")
    
    tab1, tab2, tab3 = st.tabs(["📋 Cadastro", "🛒 Nova Compra", "📊 Histórico"])
    
    with tab1:
        if len(df_fornecedores) > 0:
            c1, c2 = st.columns(2)
            with c1:
                criar_kpi("🏭", "Total", str(len(df_fornecedores)))
            with c2:
                ativos = (df_fornecedores["ativo"] == True).sum() if "ativo" in df_fornecedores.columns else len(df_fornecedores)
                criar_kpi("✅", "Ativos", str(ativos))
            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(df_fornecedores, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhum fornecedor cadastrado")
    
    with tab2:
        st.markdown("<div class='move-card'><div class='move-card-title'>🛒 Registrar Nova Compra</div>", unsafe_allow_html=True)
        
        with st.form("form_nova_compra"):
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                data_compra = st.date_input("Data", datetime(2025, 12, 21))
            with c2:
                unidades = obter_unidades_ativas()
                loja_compra = st.selectbox("Loja", [u["nome"] for u in unidades])
            with c3:
                fornecedor = st.selectbox("Fornecedor", df_fornecedores["nome"].tolist() if len(df_fornecedores) > 0 else ["--"])
            with c4:
                num_fatura = st.text_input("Nº Fatura")
            
            st.markdown("---")
            st.markdown("**Itens da Compra:**")
            
            itens = []
            for i in range(5):
                cols = st.columns([3, 1, 1, 1, 1])
                with cols[0]:
                    item = st.text_input(f"Item {i+1}", key=f"item_{i}")
                with cols[1]:
                    qtd = st.number_input("Qtd", min_value=0.0, step=0.1, key=f"qtd_{i}")
                with cols[2]:
                    unidade = st.selectbox("Un", ["kg", "un", "L", "cx", "pct"], key=f"un_{i}")
                with cols[3]:
                    preco = st.number_input("€/Un", min_value=0.0, step=0.01, key=f"preco_{i}")
                with cols[4]:
                    categoria = st.selectbox("Cat", ["Bebidas", "Carnes", "Vegetais", "Secos", "Limpeza"], key=f"cat_{i}")
                
                if item and qtd > 0 and preco > 0:
                    itens.append({"item": item, "quantidade": qtd, "unidade": unidade, "preco_unitario": preco, "categoria": categoria, "valor_total": qtd * preco})
            
            st.markdown("---")
            taxa_iva = st.selectbox("Taxa IVA (%)", [0, 6, 13, 23], index=3)
            
            subtotal = sum([it["valor_total"] for it in itens])
            iva = subtotal * taxa_iva / 100
            total = subtotal + iva
            
            st.markdown(f"<div style='background:#F1F5F9;padding:1rem;border-radius:8px;'><strong>Subtotal:</strong> € {subtotal:.2f} | <strong>IVA:</strong> € {iva:.2f} | <strong>TOTAL:</strong> € {total:.2f}</div>", unsafe_allow_html=True)
            
            submitted = st.form_submit_button("💾 Registrar Compra", use_container_width=True)
            
            if submitted:
                if len(itens) > 0 and num_fatura:
                    for it in itens:
                        compra_data = {
                            "data": data_compra.strftime("%Y-%m-%d"),
                            "loja": loja_compra,
                            "fornecedor": fornecedor,
                            "numero_fatura": num_fatura,
                            "item": it["item"],
                            "categoria": it["categoria"],
                            "quantidade": it["quantidade"],
                            "unidade": it["unidade"],
                            "preco_unitario": it["preco_unitario"],
                            "valor_item": it["valor_total"],
                            "taxa_iva": taxa_iva,
                            "valor_iva": it["valor_total"] * taxa_iva / 100,
                            "valor_com_iva": it["valor_total"] * (1 + taxa_iva / 100),
                        }
                        salvar_compra(compra_data)
                        atualizar_estoque(it["item"], it["quantidade"], loja_compra)
                    
                    st.success(f"✅ Compra registrada! {len(itens)} itens | Total: € {total:.2f}")
                    st.info("📊 Impacto: DRE atualizado, Estoque incrementado, Food Cost recalculado")
                    st.rerun()
                else:
                    st.warning("Preencha pelo menos um item e o número da fatura")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab3:
        df_compras = carregar_compras()
        
        st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
        unidades = obter_unidades_ativas()
        loja_hist = st.sidebar.selectbox("Filtrar por Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_hist")
        
        if len(df_compras) > 0:
            df_h = df_compras.copy()
            if loja_hist != "Todas" and "loja" in df_h.columns:
                df_h = df_h[df_h["loja"] == loja_hist]
            
            total_gasto = df_h["valor_com_iva"].sum() if "valor_com_iva" in df_h.columns else 0
            num_faturas = df_h["numero_fatura"].nunique() if "numero_fatura" in df_h.columns else len(df_h)
            
            c1, c2 = st.columns(2)
            with c1:
                criar_kpi("💰", "Total Gasto", f"€ {total_gasto:,.0f}")
            with c2:
                criar_kpi("📋", "Faturas", str(num_faturas))
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.dataframe(df_h, use_container_width=True, hide_index=True)
        else:
            st.info("Nenhuma compra registrada")

# ==================== FINANCEIRO ====================
elif pagina == "💹 Financeiro":
    page_header("Financeiro", "Fluxo de caixa e análise financeira")
    
    st.sidebar.markdown("<div class='sidebar-section'>Filtros</div>", unsafe_allow_html=True)
    unidades = obter_unidades_ativas()
    loja_fin = st.sidebar.selectbox("Selecione a Loja", ["Todas"] + [u["nome"] for u in unidades], key="loja_fin")
    
    df_compras = carregar_compras()
    simbolo = CONFIG.get("simbolo_moeda", "€")
    
    if df_vendas is not None:
        kpis = calcular_kpis_periodo(df_vendas, df_compras, df_folha, df_custos_fixos, loja_fin)
        
        tab1, tab2 = st.tabs(["📊 Resumo Financeiro", "📈 Fluxo de Caixa"])
        
        with tab1:
            c1, c2, c3 = st.columns(3)
            with c1:
                criar_kpi("📥", "Receitas", f"{simbolo} {kpis['receita_total']:,.0f}")
            with c2:
                despesas = kpis["food_cost"] + kpis["labor_cost"] + kpis["custos_fixos"]
                criar_kpi("📤", "Despesas", f"{simbolo} {despesas:,.0f}")
            with c3:
                status = "ok" if kpis["lucro_liquido"] >= 0 else "danger"
                criar_kpi("💰", "Saldo", f"{simbolo} {kpis['lucro_liquido']:,.0f}", status=status)
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Custos fixos
            st.markdown("<div class='move-card'><div class='move-card-title'>Custos Fixos Mensais</div>", unsafe_allow_html=True)
            if df_custos_fixos is not None and len(df_custos_fixos) > 0:
                st.dataframe(df_custos_fixos, use_container_width=True, hide_index=True)
            else:
                custos_config = CONFIG.get("custos_fixos_mensais", {})
                df_cf = pd.DataFrame([{"Categoria": k.capitalize(), "Valor": f"€ {v:,.2f}"} for k, v in custos_config.items()])
                st.dataframe(df_cf, use_container_width=True, hide_index=True)
            st.markdown("</div>", unsafe_allow_html=True)
        
        with tab2:
            st.info("Fluxo de caixa detalhado será implementado na próxima versão")

# ==================== CONFIGURAÇÕES ====================
elif pagina == "🔧 Configurações":
    page_header("Configurações", "Personalize sua plataforma")
    
    tab1, tab2, tab3 = st.tabs(["🏢 Negócio", "🎯 Metas", "💰 Custos Fixos"])
    
    with tab1:
        st.markdown("<div class='move-card'><div class='move-card-title'>Informações do Negócio</div>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.text_input("Nome da Empresa", value=CONFIG.get("nome_empresa", ""), disabled=True)
            st.text_input("Tipo de Negócio", value=CONFIG.get("tipo_negocio", "").capitalize(), disabled=True)
        with c2:
            st.text_input("Moeda", value=f"{CONFIG.get('simbolo_moeda', '€')}", disabled=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='move-card'><div class='move-card-title'>Unidades de Negócio</div>", unsafe_allow_html=True)
        for u in CONFIG.get("unidades", []):
            st.markdown(f"- **{u['nome']}** {'✅' if u.get('ativa', True) else '❌'}")
        st.markdown("</div>", unsafe_allow_html=True)
    
    with tab2:
        st.markdown("<div class='move-card'><div class='move-card-title'>Metas de KPIs</div>", unsafe_allow_html=True)
        metas = CONFIG.get("metas", {})
        
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Food Cost Máximo", f"{metas.get('food_cost_max', 35)}%")
            st.metric("Labor Cost Máximo", f"{metas.get('labor_cost_max', 35)}%")
            st.metric("Prime Cost Máximo", f"{metas.get('prime_cost_max', 65)}%")
        with c2:
            st.metric("Margem Bruta Mínima", f"{metas.get('margem_bruta_min', 60)}%")
            st.metric("Margem Líquida Mínima", f"{metas.get('margem_liquida_min', 5)}%")
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.info("💡 Para alterar metas, edite o arquivo `config.py`")
    
    with tab3:
        st.markdown("<div class='move-card'><div class='move-card-title'>Custos Fixos Mensais</div>", unsafe_allow_html=True)
        custos = CONFIG.get("custos_fixos_mensais", {})
        total_fixos = sum(custos.values())
        
        for cat, val in custos.items():
            st.markdown(f"- **{cat.capitalize()}**: € {val:,.2f}")
        
        st.markdown(f"---\n**Total Mensal**: € {total_fixos:,.2f}")
        st.markdown("</div>", unsafe_allow_html=True)
        st.info("💡 Para alterar custos fixos, edite `config.py` ou crie `custos_fixos.csv`")

# -------------------- FOOTER --------------------
st.markdown(f"<div style='text-align:center;padding:2rem 0;color:{CORES['texto_claro']};font-size:0.75rem;'><strong>MOVE</strong> Business Platform v2.0 · {CONFIG.get('nome_empresa', '')} · © 2026</div>", unsafe_allow_html=True)
