import re

def anonimizar_texto(texto: str) -> tuple[str, list[str]]:
    '''
    Remove ou mascara identificadores pessoais (PII) antes do envio ao LLM,
    atendendo ao principio de minimizacao de dados da LGPD.
    '''
    entidades_mascaradas = []

    # Mascara CPF (formatado ou apenas 11 digitos)
    if re.search(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b', texto):
        texto = re.sub(r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b', '[CPF_OCULTO]', texto)
        entidades_mascaradas.append('CPF')

    # Mascara E-mails
    if re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', texto):
        texto = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL_OCULTO]', texto)
        entidades_mascaradas.append('EMAIL')

    # Mascara Matricula ou RA (sequencias numericas de 6 a 10 digitos)
    if re.search(r'\b(?:matricula|ra)\s*(?:e|:)?\s*\d{6,10}\b', texto, flags=re.IGNORECASE):
        texto = re.sub(
            r'(\b(?:matricula|ra)\s*(?:e|:)?\s*)\d{6,10}\b',
            r'\1[ID_ACADEMICO_OCULTO]',
            texto,
            flags=re.IGNORECASE
        )
        entidades_mascaradas.append('ID_ACADEMICO')

    return texto, entidades_mascaradas
