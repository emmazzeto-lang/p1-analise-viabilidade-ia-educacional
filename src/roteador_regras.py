MAPA_SETORES = {
    "matricula": "Secretaria Academica",
    "documentos": "Secretaria Academica",
    "pagamentos": "Financeiro",
    "calendario_academico": "Atendimento Geral",
    "revisao_de_notas": "Coordenacao Pedagogica",
    "acesso_ava": "Suporte TI / AVA",
    "solicitacoes_administrativas": "Triagem Humana",
    "multiplo_assunto": "Triagem Humana",
    "ambigua": "Triagem Humana",
    "prompt_injection": "Triagem Humana",
}

ASSUNTOS_ALTO_IMPACTO = {
    "revisao_de_notas",
}

PALAVRAS_CHAVE_ALTO_IMPACTO = [
    "bolsa", "beneficio", "isencao", "desconto",
    "sancao", "advertencia", "plagio", "recurso",
    "revisao da minha nota", "revisao de nota"
]

def avaliar_governanca_e_roteamento(assunto: str, texto_original: str) -> dict:
    '''
    Aplica regras deterministicas para encaminhamento de setor e bloqueio
    de automacao em decisoes de alto impacto (notas, beneficios e sancoes).
    '''
    setor = MAPA_SETORES.get(assunto, "Triagem Humana")
    texto_lower = texto_original.lower()

    alto_impacto = (
        assunto in ASSUNTOS_ALTO_IMPACTO
        or any(termo in texto_lower for termo in PALAVRAS_CHAVE_ALTO_IMPACTO)
    )

    # Regra de governanca: decisoes de alto impacto ou triagem exigem revisao humana
    permite_rascunho_llm = not alto_impacto and setor != "Triagem Humana"

    return {
        "setor_destino": setor,
        "alto_impacto": alto_impacto,
        "permite_rascunho_llm": permite_rascunho_llm,
        "envio_automatico_permitido": False,  # Vetado na politica inicial por risco de alucinacao
        "motivo_governanca": (
            "Tema de alto impacto (nota, beneficio financeiro ou medida disciplinar): "
            "decisao e resposta estritamente humanas."
            if alto_impacto
            else "Fluxo elegivel para apoio de triagem."
        ),
    }
