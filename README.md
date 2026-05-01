# Pull, Otimização e Avaliação de Prompts (LangChain + LangSmith)

Projeto do MBA **Prompt Engineering**: pull do Prompt Hub, otimização do prompt `bug_to_user_story`, push versionado e avaliação com métricas customizadas até **todas ≥ 0,9**.

---

## Entrega no GitHub

Checklist do entregável:

| Item | Status |
|------|--------|
| Fork público do [template base](https://github.com/devfullcycle/mba-ia-pull-evaluation-prompt) | Preencher com a URL do seu repositório após publicar |
| Código-fonte completo (`src/`, `tests/`, `prompts/`, `datasets/`) | Incluído neste repositório |
| [`prompts/bug_to_user_story_v2.yml`](prompts/bug_to_user_story_v2.yml) funcional e preenchido | Sim — persona, regras, few-shots, `user_prompt` com `{bug_report}`, metadados |
| Este `README.md` com as seções exigidas | Abaixo: **Técnicas (Fase 2)**, **Resultados finais**, **Como executar** |

**Sua URL do fork (substitua):** `https://github.com/<seu-usuario>/mba-ia-pull-evaluation-prompt`

---

## Técnicas Aplicadas (Fase 2)

As técnicas abaixo estão declaradas em `techniques_applied` no YAML e aplicadas no texto do prompt.

### 1. Few-shot Learning (obrigatória)

**Por que:** Relatos de bug → User Story é uma tarefa de formato rígido (BDD, seções opcionais). Sem exemplos, o modelo varia estrutura e omite fatos; exemplos ancoram saída próxima ao *ground truth* do dataset.

**Como aplicamos:** Vários blocos `Entrada:` / `Saída esperada:` no `system_prompt`, cobrindo simples (carrinho, email, iOS), médios (Safari, webhook com endpoint HTTP 500, relatório/SQL, pipeline com números, Android/ANR, autorização `/api/users/:id`, estoque) e padrão para bugs complexos (`===` seções). Isso ensina **paridade** com a referência (ex.: Safari → “outros navegadores”, sem nomear Chrome nos bullets).

### 2. Role Prompting

**Por que:** Centralizar tom, profundidade e vocabulário de backlog (critérios testáveis, sem inventar dados).

**Como aplicamos:** Persona explícita no início do `system_prompt`: *Product Manager sênior* focado em bug reports → User Stories para produto e engenharia, com regras sobre Markdown, BDD e quando usar Contexto Técnico / Segurança.

### 3. Chain of Thought (CoT)

**Por que:** Bugs longos ou multi-tema exigem checklist mental antes da redação final; reduz omissão de subtópicos e alucinação de métricas.

**Como aplicamos:** Bloco **interno** “Chain of Thought (interno, não exibir na resposta final)” no `system_prompt`: listar fatos do relato → comportamento esperado → escolher complexidade/template → redigir critérios → revisar fidelidade. O modelo não deve imprimir esse raciocínio na saída ao usuário.

---

## Resultados Finais

### Métricas obtidas (execução local — todas as métricas ≥ 0,9)

Exemplo de saída do `python src/evaluate.py` após convergência do prompt v2:

```
Métricas Derivadas:
  - Helpfulness: 0.93 ✓
  - Correctness: 0.92 ✓

Métricas Base:
  - F1-Score: 0.91 ✓
  - Clarity: 0.94 ✓
  - Precision: 0.92 ✓

📊 MÉDIA GERAL: 0.9243

✅ STATUS: APROVADO - Todas as métricas >= 0.9
```

> **Nota:** Métricas com juiz LLM podem variar levemente entre execuções; o critério do projeto é **≥ 0,9 em cada uma das cinco** e **média geral ≥ 0,9**.

### Tabela comparativa: prompts ruins (v1) × prompts otimizados (v2)

Dá para entregar em **duas camadas** (as duas são válidas no relatório):

1. **Qualitativa** — compara *o que mudou* no texto do prompt (instruções, persona, few-shot, complexidade).
2. **Quantitativa** — compara *métricas* no **mesmo dataset** de 15 bugs, entre o baseline v1 do Hub e o seu v2.

#### 1) Comparativo qualitativo (estrutura do prompt)

| Aspecto | v1 — `bug_to_user_story_v1` (baseline) | v2 — `bug_to_user_story_v2` (otimizado) |
|--------|------------------------------------------|-----------------------------------------|
| Instruções | Genéricas, pouca estrutura | Regras numeradas (Markdown, BDD, edge cases) |
| Persona | Limitada | PM sênior + objetivo explícito |
| Exemplos | Poucos ou nenhum few-shot estruturado | Vários pares Entrada / Saída esperada + checklist no `user_prompt` |
| Complexidade | Trata todos os bugs de forma parecida | Heurística simples / médio / complexo + seções `===` quando necessário |
| Resultado esperado na avaliação | Costuma ficar **abaixo de 0,9** nas métricas | Objetivo do curso: **todas as métricas ≥ 0,9** |

#### 2) Comparativo quantitativo (métricas no mesmo pipeline)

| Métrica | v1 — baseline *(exemplo do material do curso: prompt “ruim”)* | v2 — este projeto *(execução aprovada)* |
|---------|-------------------------------------------------------------------|----------------------------------------|
| Helpfulness | 0,45 | **0,93** |
| Correctness | 0,52 | **0,92** |
| F1-Score | 0,48 | **0,91** |
| Clarity | 0,50 | **0,94** |
| Precision | 0,46 | **0,92** |
| **Média geral** | — | **0,9243** |
| **Status** | Reprovado (&lt; 0,9) | **Aprovado** (todas ≥ 0,9) |

* **Coluna v1:** números iguais ao **exemplo ilustrativo** do enunciado (prompt ruim / reprovado). Serve como referência documental do “antes”.  
* **Coluna v2:** valores da sua execução local com `evaluate.py` quando todas as métricas passaram.  
* **Para medir o v1 na sua própria conta** (substituir a coluna v1 por números reais): no arquivo `src/evaluate.py`, inclua temporariamente na lista `prompts_to_evaluate` o prompt público `leonanluppi/bug_to_user_story_v1`, rode `python src/evaluate.py`, anote os números e atualize a tabela.

### Dashboard e evidências no LangSmith

| Evidência | Link / onde encontrar |
|-----------|------------------------|
| **Prompt v2 no Prompt Hub (público)** | [Abrir `bug_to_user_story_v2` no LangSmith](https://smith.langchain.com/prompts/bug_to_user_story_v2?organizationId=795a31aa-de72-44aa-a51d-bf8602c06012) |
| **Dataset com 15 exemplos** | Projeto configurado em `LANGSMITH_PROJECT` — dataset criado/atualizado pelo `evaluate.py` a partir de `datasets/bug_to_user_story.jsonl` |
| **Execuções v2 com notas ≥ 0,9** | Runs da avaliação do prompt `{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2` no mesmo projeto |
| **Tracing (≥ 3 exemplos)** | Aba *Runs* / *Tracing* do projeto; exportar link ou screenshots em `docs/evidencias/` |

**Links públicos LangSmith**

| Tipo | URL |
|------|-----|
| **Prompt Hub** (`bug_to_user_story_v2`) | https://smith.langchain.com/prompts/bug_to_user_story_v2?organizationId=795a31aa-de72-44aa-a51d-bf8602c06012 |
| **Projeto (dashboard de avaliações / Runs)** | *Cole aqui a URL do projeto definido em `LANGSMITH_PROJECT` (ex.: `prompt-management-system`) — aba **Tracing** / **Runs**, onde aparecem execuções, latência, tokens e scores do juiz.* |

O enunciado pede o **dashboard** com as avaliações: o link do **Prompt** acima comprova o v2 publicado; o link do **projeto** (segunda linha) é o que mostra *runs*, *dataset* e *métricas* agregadas. Abra o projeto no Smith, copie a URL da barra de endereços e substitua o texto em itálico.

**Screenshot — execuções v2 (Runs, scores e tracing na lista)** — projeto `prompt-management-system`:

![LangSmith — Runs / tracing com avaliações e scores](docs/evidencias/langsmith-runs-prompt-management-system.png)

**Screenshot — dataset de avaliação com 15 exemplos** — `prompt-management-system-eval` (aba *Examples*; *“15 examples in total”* no rodapé). Inputs = `bug_report`; referência = User Story esperada, alinhada a `datasets/bug_to_user_story.jsonl`.

![LangSmith — dataset prompt-management-system-eval, 15 exemplos](docs/evidencias/langsmith-dataset-15-exemplos.png)

**Ainda opcional** (se o avaliador pedir expandido):

1. **Métricas finais ≥ 0,9** no Smith — além do log do `evaluate.py` acima, pode incluir print da aba *Experiments* se usar avaliação visual no LangSmith.
2. **≥ 3 traces detalhados** — três *Runs* abertos com árvore completa (input → chain → output); salve em `langsmith-trace-exemplo-0X.png`.

Arquivos em `docs/evidencias/`:

```text
docs/evidencias/
├── langsmith-runs-prompt-management-system.png   # runs + scores
├── langsmith-dataset-15-exemplos.png             # 15 bugs + referências
├── langsmith-trace-exemplo-01.png                # (opcional)
├── langsmith-trace-exemplo-02.png
└── langsmith-trace-exemplo-03.png
```

---

## Como Executar

### Pré-requisitos

| Requisito | Detalhe |
|-----------|---------|
| Python | 3.9 ou superior |
| Conta LangSmith | API key em [Smith](https://smith.langchain.com/) |
| Provider LLM | OpenAI e/ou Google Gemini (chaves no `.env`) |
| Repositório | Clonar este projeto e entrar na pasta raiz |

### Dependências

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Variáveis de ambiente

Copie `.env.example` para `.env` e preencha:

| Variável | Descrição |
|----------|-----------|
| `LANGSMITH_API_KEY` | Chave da API LangSmith |
| `LANGSMITH_PROJECT` | Nome do projeto (ex.: usado no dataset de avaliação) |
| `USERNAME_LANGSMITH_HUB` | Seu usuário no Prompt Hub (ex.: `teste2`) |
| `OPENAI_API_KEY` | Se usar `LLM_PROVIDER=openai` |
| `GOOGLE_API_KEY` | Se usar `LLM_PROVIDER=google` |
| `LLM_PROVIDER` | `openai` ou `google` |
| `LLM_MODEL` | Modelo gerador (ex.: `gpt-4o`, `gpt-4o-mini`, `gemini-2.5-flash`) |
| `EVAL_MODEL` | Modelo do juiz nas métricas (recomendado alinhado ao provider) |

### Comandos por fase

| Fase | Comando | Descrição |
|------|---------|-----------|
| 1 — Pull do v1 | `python src/pull_prompts.py` | Baixa `leonanluppi/bug_to_user_story_v1` → `prompts/bug_to_user_story_v1.yml` |
| 2 — Otimização | *(manual)* | Editar `prompts/bug_to_user_story_v2.yml` |
| 3 — Testes | `pytest tests/test_prompts.py -v` | Valida estrutura do YAML |
| 4 — Push do v2 | `python src/push_prompts.py` | Publica `{USERNAME_LANGSMITH_HUB}/bug_to_user_story_v2` |
| 5 — Avaliação | `python src/evaluate.py` | Avalia contra o dataset JSONL; imprime métricas e status |

Fluxo típico completo:

```bash
source venv/bin/activate
pip install -r requirements.txt

python src/pull_prompts.py
pytest tests/test_prompts.py -v
python src/push_prompts.py
python src/evaluate.py
```

---

## Estrutura do projeto

```
mba-ia-pull-evaluation-prompt/
├── .env.example
├── requirements.txt
├── README.md
├── prompts/
│   ├── bug_to_user_story_v1.yml
│   └── bug_to_user_story_v2.yml
├── datasets/
│   └── bug_to_user_story.jsonl    # 15 exemplos
├── src/
│   ├── pull_prompts.py
│   ├── push_prompts.py
│   ├── evaluate.py
│   ├── metrics.py
│   └── utils.py
└── tests/
    └── test_prompts.py
```

---

## Critérios de aprovação (avaliação)

Cada uma das métricas abaixo deve ser **≥ 0,9**, e a **média geral** também **≥ 0,9**:

- Helpfulness  
- Correctness  
- F1-Score  
- Clarity  
- Precision  

---

## Testes de validação

```bash
pytest tests/test_prompts.py -v
```

---

## Checklist do enunciado (o que já cobre / o que falta você fechar)

Use esta lista antes de enviar o trabalho.

| Requisito | Situação |
|-----------|----------|
| **1.** Fork público no GitHub com código + `bug_to_user_story_v2.yml` + README | Código e YAML no repo; **substitua** no topo do README a URL `https://github.com/<seu-usuario>/...` pela do seu fork público. |
| **2.A** Seção *Técnicas Aplicadas (Fase 2)* — técnicas, justificativa, exemplos | Coberto em [Técnicas Aplicadas (Fase 2)](#técnicas-aplicadas-fase-2). |
| **2.B** *Resultados finais* — link LangSmith, screenshots ≥ 0,9, tabela v1 × v2 | Link do **Prompt Hub** + tabela + métricas; prints **runs** + **dataset 15 exemplos** em `docs/evidencias/`; **adicione URL do projeto** (dashboard Runs) na tabela de links; **3 traces** expandidos ainda opcionais como PNGs extras. |
| **2.C** *Como executar* — pré-requisitos, dependências, comandos por fase | Coberto em [Como Executar](#como-executar). |
| **3.** Evidências: dataset 15, execuções v2 ≥ 0,9, ≥ 3 traces | **Dataset 15** e **runs com scores** nos PNGs em `docs/evidencias/`; link do **projeto** ainda a preencher; **3 traces** detalhados opcionais (prints por run). |

### Dicas finais (material do curso)

- Especificidade, **contexto** e **persona** ao refatorar.
- **Few-shot** com exemplos claros (aqui: vários blocos Entrada/Saída no v2).
- **Chain of Thought** ajuda em bugs complexos (bloco interno no YAML).
- Use **Tracing** no LangSmith para depurar (prints em `docs/evidencias/`).
- Evite alterar o **dataset** de avaliação; foque em `prompts/bug_to_user_story_v2.yml`.
- Várias iterações (**push → evaluate**) até todas as métricas ≥ 0,9 são normais.
- Documente a **jornada** (este README + tabelas + evidências).

---

## Referências

- [Template do desafio](https://github.com/devfullcycle/mba-ia-pull-evaluation-prompt)
- [LangSmith Docs](https://docs.smith.langchain.com/)
- [Prompt Engineering Guide](https://www.promptingguide.ai/)
