# Relatório de Análise de Viabilidade Técnica — Triagem e Atendimento Estudantil com IA

## 1. Compreensão e Decomposição do Problema (Nível Básico)

### 1.1 Contexto e Pergunta Motriz
Uma instituição de ensino digital recebe milhares de mensagens mensais distribuídas em sete temas principais (matrícula, documentos, pagamentos, calendário acadêmico, revisão de notas, acesso ao AVA e solicitações administrativas). Diante da pergunta motriz — *"Esse problema deveria realmente ser resolvido com inteligência artificial?"* — a análise demonstra que **não se deve adotar uma automação integral por IA**, mas sim uma **arquitetura híbrida** que combina regras determinísticas, filtros de privacidade e uso restrito de LLM sob supervisão humana.

### 1.2 Decomposição das Atividades Propostas

| Atividade Proposta | Abordagem Recomendada | Uso de LLM? | Justificativa Técnica, Ética e Operacional |
| **1. Classificar mensagens por assunto** | LLM com validação de saída e *fallback* | **Sim (Apoio)** | Alta variabilidade linguística nas mensagens dos alunos justifica o uso de LLM para interpretação semântica e extração de intenção. |
| **2. Identificar prioridade da solicitação** | Híbrida (Regras + LLM) | **Parcial** | Prazos críticos (ex.: fechamento de matrícula no dia) são detectados com precisão por regras/palavras-chave; urgência subjetiva pode ser sinalizada pelo LLM. |
| **3. Encaminhar ao setor responsável** | Código determinístico (Tabela de mapeamento) | **Não** | Uma vez definido o assunto, o roteamento é uma relação lógica fixa (ssunto -> setor). Usar LLM aqui adiciona latência, custo e risco de erro desnecessário. |
| **4. Produzir rascunho de resposta** | LLM como copiloto (*Human-in-the-Loop*) | **Sim (Supervisionado)** | Reduz o tempo de redação para dúvidas informacionais (acesso ao AVA, emissão de documentos), exigindo validação do atendente antes do envio. |
| **5. Enviar respostas automáticas simples** | Vetado na fase inicial (apenas FAQ estático) | **Não** | Risco elevado de alucinação de datas, regras financeiras ou links inexistentes, gerando passivo operacional e desinformação aos estudantes. |
| **6. Apoiar decisões (notas, benefícios, sanções)** | Estritamente humano (Vetado para IA) | **Não** | Decisões de alto impacto sobre direitos acadêmicos, concessão financeira e medidas disciplinares não podem ser delegadas ou influenciadas por modelos probabilísticos opacos. |

### 1.3 Limitações Intrínsecas dos LLMs Aplicadas ao Caso (C05)
1. **Alucinação factual:** Modelos de linguagem preveem tokens prováveis e não consultam bases acadêmicas em tempo real; podem inventar prazos do calendário ou regras de isenção.
2. **Não determinismo:** Entradas semelhantes podem gerar classificações ou tons distintos sem controle rigoroso de temperatura e validação estruturada no código.
3. **Ausência de garantias de saída estruturada na infraestrutura alvo:** Como o ambiente institucional oferece apenas geração textual sem *tool calling* nativo garantido, a aplicação precisa validar e tratar desvios de formatação via código.
4. **Exposição de Dados Pessoais (LGPD):** Mensagens contêm CPFs, matrículas, dados financeiros e histórico de notas. O envio direto de texto bruto ao modelo viola o princípio da minimização de dados, exigindo anonimização prévia por regex/regras antes da chamada ao LLM.
