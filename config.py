# ==================== MOVE BUSINESS PLATFORM ====================
# Ficheiro de configuração principal
# Edite este ficheiro para personalizar a plataforma para o seu negócio
# ================================================================

CONFIG = {
    "nome_empresa": "Burger House",
    "tipo_negocio": "restauracao",
    "icone": "🔥",
    "simbolo_moeda": "€",

    # Módulos activos (True = visível no menu, False = oculto)
    "modulos": {
        "dashboard":      True,
        "financeiro":     True,
        "inventario":     True,
        "compras":        True,
        "fornecedores":   True,
        "cmv":            True,
        "dre":            True,
        "previsoes":      True,
        "configuracoes":  True,
        "fichas_tecnicas":True,
        "metas":          True,
    },

    # Terminologia customizável por tipo de negócio
    "termos": {
        "unidade":  "Loja",
        "cliente":  "Cliente",
        "produto":  "Produto",
        "venda":    "Venda",
    },

    # Unidades de negócio (adicione ou remova conforme necessário)
    "unidades": [
        {"id": 1, "nome": "Norte", "ativa": True},
        {"id": 2, "nome": "Sul",   "ativa": True},
    ],

    # Canais de venda e respectivas colunas no CSV de vendas
    "canais_venda": [
        {"id": "loja",  "nome": "Sala",      "ativo": True, "coluna_csv": "vendas_sala"},
        {"id": "uber",  "nome": "Uber Eats", "ativo": True, "coluna_csv": "entregas_uber"},
        {"id": "glovo", "nome": "Glovo",     "ativo": True, "coluna_csv": "entregas_glovo"},
        {"id": "bolt",  "nome": "Bolt",      "ativo": True, "coluna_csv": "entregas_bolt"},
    ],

    # Metas de KPIs (em %)
    # Altere estes valores conforme os objectivos do negócio
    "metas": {
        "food_cost_max":      35,   # Food Cost máximo aceitável
        "labor_cost_max":     35,   # Labor Cost máximo aceitável
        "prime_cost_max":     65,   # Prime Cost máximo aceitável
        "margem_bruta_min":   60,   # Margem Bruta mínima desejada
        "margem_liquida_min":  5,   # Margem Líquida mínima desejada
    },

    # Custos fixos mensais em € (utilizados para cálculo do Break-Even)
    # Actualizar mensalmente ou conforme alterações contratuais
    "custos_fixos_mensais": {
        "aluguel":        3500,
        "energia":         800,
        "agua":            200,
        "internet":         80,
        "seguros":         300,
        "contabilidade":   250,
        "outros":          500,
    },
}


# ==================== FUNÇÕES AUXILIARES ====================
# Utilizadas pelo app.py — não alterar as assinaturas

def obter_termo(chave: str, maiuscula: bool = False) -> str:
    """Retorna o termo configurado para uma chave (ex: 'unidade' → 'Loja')."""
    termo = CONFIG["termos"].get(chave, chave)
    return termo.capitalize() if maiuscula else termo


def modulo_ativo(modulo: str) -> bool:
    """Verifica se um módulo está activo na configuração."""
    return CONFIG["modulos"].get(modulo, False)


def obter_unidades_ativas() -> list:
    """Retorna a lista de unidades de negócio activas."""
    return [u for u in CONFIG.get("unidades", []) if u.get("ativa", True)]


def obter_canais_ativos() -> list:
    """Retorna a lista de canais de venda activos."""
    return [c for c in CONFIG.get("canais_venda", []) if c.get("ativo", True)]
