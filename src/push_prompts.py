"""
Script para fazer push de prompts otimizados ao LangSmith Prompt Hub.

Este script:
1. Lê os prompts otimizados de prompts/bug_to_user_story_v1.yml
2. Valida os prompts
3. Faz push PÚBLICO para o LangSmith Hub
4. Adiciona metadados (tags, descrição, técnicas utilizadas)

SIMPLIFICADO: Código mais limpo e direto ao ponto.
"""

import os
import sys
from dotenv import load_dotenv
from langchain import hub
from langchain_core.prompts import ChatPromptTemplate
from utils import load_yaml, check_env_vars, print_section_header

load_dotenv()


def push_prompt_to_langsmith(prompt_name: str, prompt_data: dict) -> bool:
    """
    Faz push do prompt otimizado para o LangSmith Hub (PÚBLICO).

    Args:
        prompt_name: Nome do prompt
        prompt_data: Dados do prompt

    Returns:
        True se sucesso, False caso contrário
    """
    try:
        system_prompt = prompt_data.get("system_prompt", "").strip()
        user_prompt = prompt_data.get("user_prompt", "{bug_report}").strip()

        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt),
                ("human", user_prompt),
            ]
        )

        tags = prompt_data.get("tags", [])
        techniques = prompt_data.get("techniques_applied", [])
        description = prompt_data.get("description", "Prompt otimizado para converter bugs em user stories")
        full_description = (
            f"{description}\n\n"
            f"Técnicas: {', '.join(techniques) if techniques else 'N/A'}\n"
            f"Tags: {', '.join(tags) if tags else 'N/A'}"
        )

        print(f"Fazendo push público: {prompt_name}")
        try:
            hub.push(prompt_name, object=prompt, description=full_description, is_public=True)
        except TypeError:
            # Compatibilidade com versões de API que não aceitam todos os kwargs.
            hub.push(prompt_name, object=prompt)
        print("   ✓ Push realizado com sucesso")
        return True
    except Exception as e:
        print(f"   ❌ Erro no push: {e}")
        return False


def validate_prompt(prompt_data: dict) -> tuple[bool, list]:
    """
    Valida estrutura básica de um prompt (versão simplificada).

    Args:
        prompt_data: Dados do prompt

    Returns:
        (is_valid, errors) - Tupla com status e lista de erros
    """
    errors = []

    required_fields = ["description", "system_prompt", "user_prompt", "version"]
    for field in required_fields:
        if not prompt_data.get(field):
            errors.append(f"Campo obrigatório faltando ou vazio: {field}")

    system_prompt = prompt_data.get("system_prompt", "")
    user_prompt = prompt_data.get("user_prompt", "")
    full_text = f"{system_prompt}\n{user_prompt}"

    if "[TODO]" in full_text or "TODO" in full_text:
        errors.append("Prompt contém TODOs pendentes")

    techniques = prompt_data.get("techniques_applied", [])
    if not isinstance(techniques, list) or len(techniques) < 2:
        errors.append("É necessário listar ao menos 2 técnicas em techniques_applied")

    return (len(errors) == 0, errors)


def main():
    """Função principal"""
    print_section_header("PUSH DE PROMPTS OTIMIZADOS")

    required_vars = ["LANGSMITH_API_KEY", "USERNAME_LANGSMITH_HUB"]
    if not check_env_vars(required_vars):
        return 1

    prompt_file = "prompts/bug_to_user_story_v2.yml"
    yaml_data = load_yaml(prompt_file)
    if not yaml_data:
        return 1

    if "bug_to_user_story_v2" not in yaml_data:
        print("❌ Estrutura inválida: chave 'bug_to_user_story_v2' não encontrada no YAML")
        return 1

    prompt_data = yaml_data["bug_to_user_story_v2"]
    is_valid, errors = validate_prompt(prompt_data)
    if not is_valid:
        print("❌ Prompt inválido:")
        for err in errors:
            print(f"   - {err}")
        return 1

    username = os.getenv("USERNAME_LANGSMITH_HUB")
    prompt_name = f"{username}/bug_to_user_story_v2"

    success = push_prompt_to_langsmith(prompt_name, prompt_data)
    if not success:
        return 1

    print("\n✅ Push concluído.")
    print(f"🔗 Prompt publicado: {prompt_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
