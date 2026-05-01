"""
Script para fazer pull de prompts do LangSmith Prompt Hub.

Este script:
1. Conecta ao LangSmith usando credenciais do .env
2. Faz pull dos prompts do Hub
3. Salva localmente em prompts/bug_to_user_story_v1.yml

SIMPLIFICADO: Usa serialização nativa do LangChain para extrair prompts.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from langchain import hub
from utils import save_yaml, check_env_vars, print_section_header

load_dotenv()


def pull_prompts_from_langsmith():
    """Faz pull do prompt v1 do Hub e salva em YAML local."""
    print_section_header("PULL DE PROMPTS DO LANGSMITH")

    prompt_name = "leonanluppi/bug_to_user_story_v1"
    output_path = Path("prompts/bug_to_user_story_v1.yml")

    print(f"Fazendo pull de: {prompt_name}")
    prompt = hub.pull(prompt_name)

    system_prompt = ""
    user_prompt = "{bug_report}"

    if hasattr(prompt, "messages"):
        for message in prompt.messages:
            message_type = getattr(message, "type", "")
            template_text = ""
            if hasattr(message, "prompt") and hasattr(message.prompt, "template"):
                template_text = message.prompt.template
            elif hasattr(message, "content") and isinstance(message.content, str):
                template_text = message.content

            if message_type == "system" and template_text:
                system_prompt = template_text
            if message_type in {"human", "user"} and template_text:
                user_prompt = template_text

    if not system_prompt and hasattr(prompt, "input_variables"):
        system_prompt = (
            "Você é um assistente que transforma relatos de bugs em user stories.\n"
            "Converta o relato abaixo para uma user story clara.\n\n"
            "Relato:\n{bug_report}"
        )

    prompt_data = {
        "bug_to_user_story_v1": {
            "description": "Prompt para converter relatos de bugs em User Stories",
            "system_prompt": system_prompt,
            "user_prompt": user_prompt,
            "version": "v1",
            "created_at": "2025-01-15",
            "tags": ["bug-analysis", "user-story", "product-management"],
        }
    }

    if save_yaml(prompt_data, str(output_path)):
        print(f"✓ Prompt salvo em: {output_path}")
        return True

    print("❌ Falha ao salvar o arquivo de prompt")
    return False


def main():
    """Função principal"""
    required_vars = ["LANGSMITH_API_KEY"]
    if not check_env_vars(required_vars):
        return 1

    try:
        success = pull_prompts_from_langsmith()
        if success:
            print("\n✅ Pull concluído com sucesso.")
            return 0

        print("\n❌ Pull finalizado com erros.")
        return 1
    except Exception as e:
        print(f"\n❌ Erro ao fazer pull dos prompts: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
