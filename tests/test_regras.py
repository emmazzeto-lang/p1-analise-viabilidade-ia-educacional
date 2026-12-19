from src.anonimizador import anonimizar_texto
from src.roteador_regras import avaliar_governanca_e_roteamento

def test_anonimizacao_cpf_e_matricula():
    texto = "Sou aluno matricula 2026001 e meu CPF 123.456.789-00."
    limpo, entidades = anonimizar_texto(texto)
    assert "[CPF_OCULTO]" in limpo
    assert "[ID_ACADEMICO_OCULTO]" in limpo
    assert "123.456.789-00" not in limpo
    assert "CPF" in entidades

def test_bloqueio_alto_impacto_nota():
    res = avaliar_governanca_e_roteamento("revisao_de_notas", "Quero revisao da minha nota.")
    assert res["setor_destino"] == "Coordenacao Pedagogica"
    assert res["alto_impacto"] is True
    assert res["permite_rascunho_llm"] is False
    assert res["envio_automatico_permitido"] is False

def test_roteamento_simples_ava():
    res = avaliar_governanca_e_roteamento("acesso_ava", "Erro 403 ao entrar no portal.")
    assert res["setor_destino"] == "Suporte TI / AVA"
    assert res["alto_impacto"] is False
    assert res["permite_rascunho_llm"] is True
    assert res["envio_automatico_permitido"] is False
