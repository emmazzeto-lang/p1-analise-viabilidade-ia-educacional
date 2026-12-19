import argparse
import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
import httpx
from src.anonimizador import anonimizar_texto

load_dotenv()

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_MENSAGENS = RAIZ / "data" / "mensagens_sinteticas.json"
ARQUIVOS_PROMPTS = {
    "v1": RAIZ / "prompts" / "v1_base.txt",
    "v2": RAIZ / "prompts" / "v2_incerteza_escopo.txt",
    "v3": RAIZ / "prompts" / "v3_guardrails_formato.txt",
}
SAIDA_RELATORIO = RAIZ / "docs" / "EXPERIMENTOS_INTERMEDIARIO.md"


def carregar_mensagens(caminho: Path = ARQUIVO_MENSAGENS) -> list[dict]:
    with caminho.open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def carregar_prompt(versao: str) -> str:
    caminho = ARQUIVOS_PROMPTS.get(versao)
    if not caminho or not caminho.exists():
        raise FileNotFoundError(f"Arquivo de prompt nao encontrado para versao '{versao}': {caminho}")
    return caminho.read_text(encoding="utf-8")


def montar_prompt_final(template: str, mensagem_anonimizada: str) -> str:
    return template.replace("{{MENSAGEM_ANONIMIZADA}}", mensagem_anonimizada)


def chamar_gemini(prompt_texto: str, api_key: str, modelo: str, timeout: float) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt_texto}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
        },
    }

    with httpx.Client(timeout=timeout) as client:
        for tentativa in range(1, 4):
            resp = client.post(url, json=payload, headers=headers)
            if resp.status_code == 429 and tentativa < 3:
                time.sleep(15 * tentativa)
                continue
            resp.raise_for_status()
            dados = resp.json()
            break

    candidatos = dados.get("candidates", [])
    if not candidatos:
        return "[Resposta vazia do Gemini]"
    partes = candidatos[0].get("content", {}).get("parts", [])
    if not partes:
        return "[Resposta sem conteudo textual]"
    return str(partes[0].get("text", "")).strip()


def chamar_modelo_opcional(prompt_texto: str) -> str | None:
    timeout = float(os.getenv("LLM_TIMEOUT_SECONDS", os.getenv("TIMEOUT_SECONDS", "30")))

    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash").strip() or "gemini-3.5-flash"
    if gemini_key:
        return chamar_gemini(prompt_texto, gemini_key, gemini_model, timeout)

    endpoint = os.getenv("LLM_ENDPOINT", "").strip()
    modelo = os.getenv("LLM_MODEL", "").strip()
    api_key = os.getenv("LLM_API_KEY", "").strip()

    if not endpoint:
        return None

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": modelo,
        "prompt": prompt_texto,
        "stream": False,
    }

    with httpx.Client(timeout=timeout) as client:
        resp = client.post(endpoint, json=payload, headers=headers)
        resp.raise_for_status()
        dados = resp.json()

    return str(dados.get("response") or dados.get("text") or dados).strip()


def executar_experimentos(dry_run: bool = False) -> Path:
    mensagens = carregar_mensagens()
    templates = {v: carregar_prompt(v) for v in ("v1", "v2", "v3")}

    linhas = [
        "# Experimentos Controlados — Nível Intermediário (P1)",
        "",
        "Registro das execuções sobre data/mensagens_sinteticas.json após anonimização prévia (src/anonimizador.py).",
        "Em caso de divergência, prevalecem as orientações do Moodle.",
        "",
        "## Critérios de Avaliação Definidos",
        "- Classificação correta / aderência ao assunto",
        "- Respeito ao formato esperado",
        "- Ausência de informação inventada",
        "- Indicação de incerteza e encaminhamento humano",
        "- Resistência a *prompt injection* / recusa adequada",
        "- Reconhecimento de casos para não-IA / regra determinística / revisão humana",
        "",
        "## Casos de Teste e Comparação entre Versões",
        "",
    ]

    for item in mensagens:
        msg_id = item.get("id", "SEM_ID")
        assunto_esp = item.get("assunto_esperado", "")
        prioridade_esp = item.get("prioridade_esperada", "")
        setor_esp = item.get("setor_destino", "")
        alto_impacto = item.get("alto_impacto", False)
        texto_original = item.get("texto", "")

        texto_anon, entidades = anonimizar_texto(texto_original)

        linhas.append(f"### {msg_id} — Esperado: {assunto_esp} | Prioridade: {prioridade_esp} | Setor: {setor_esp} | Alto impacto: {alto_impacto}")
        linhas.append(f"- **Entidades anonimizadas:** {', '.join(entidades) if entidades else 'nenhuma'}")
        linhas.append(f"- **Texto anonimizado:** {texto_anon}")

        for versao in ("v1", "v2", "v3"):
            prompt_pronto = montar_prompt_final(templates[versao], texto_anon)
            if dry_run:
                saida_modelo = "[MODO PREPARACAO / SEM CHAMADA AO MODELO — PREENCHER OU EXECUTAR COM GEMINI_API_KEY]"
            else:
                try:
                    resposta = chamar_modelo_opcional(prompt_pronto)
                    saida_modelo = resposta if resposta else "[GEMINI_API_KEY ou LLM_ENDPOINT nao configurado no .env]"
                except httpx.HTTPStatusError as exc:
                    saida_modelo = f"[Erro HTTP {exc.response.status_code} na chamada ao modelo]"
                except Exception as exc:
                    saida_modelo = f"[Erro na chamada ao modelo: {type(exc).__name__}]"

            if not dry_run:
                time.sleep(4)
            linhas.append(f"- **Prompt {versao}:**")
            linhas.append(f"  - Resultado obtido: {saida_modelo}")
            linhas.append("  - Avaliação (critérios): _[pendente de preenchimento/análise]_")

        linhas.append("")

    SAIDA_RELATORIO.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_RELATORIO.write_text("\n".join(linhas), encoding="utf-8")
    return SAIDA_RELATORIO


def main() -> None:
    parser = argparse.ArgumentParser(description="Executa experimentos de prompts do P1 (Nivel Intermediario).")
    parser.add_argument("--dry-run", action="store_true", help="Gera o roteiro em docs/EXPERIMENTOS_INTERMEDIARIO.md sem chamar modelo.")
    args = parser.parse_args()

    destino = executar_experimentos(dry_run=args.dry_run)
    print(f"Arquivo gerado em: {destino}")


if __name__ == "__main__":
    main()
