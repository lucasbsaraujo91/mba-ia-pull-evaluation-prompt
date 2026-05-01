"""
Testes automatizados para validação de prompts (pytest).

1. test_prompt_has_system_prompt — campo existe e não está vazio
2. test_prompt_has_role_definition — persona (ex.: Product Manager)
3. test_prompt_mentions_format — Markdown ou User Story padrão
4. test_prompt_has_few_shot_examples — exemplos entrada/saída (Few-shot)
5. test_prompt_no_todos — sem placeholder [TODO]
6. test_minimum_techniques — ≥ 2 técnicas nos metadados YAML
"""
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils import validate_prompt_structure

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROMPT_V2_PATH = PROJECT_ROOT / "prompts" / "bug_to_user_story_v2.yml"


@pytest.fixture(scope="module")
def bug_to_user_story_v2() -> dict:
    with open(PROMPT_V2_PATH, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    assert "bug_to_user_story_v2" in data
    return data["bug_to_user_story_v2"]


class TestPrompts:
    def test_prompt_has_system_prompt(self, bug_to_user_story_v2: dict):
        """1. Verifica se o campo existe e não está vazio."""
        assert "system_prompt" in bug_to_user_story_v2
        assert bug_to_user_story_v2["system_prompt"].strip() != ""

    def test_prompt_has_role_definition(self, bug_to_user_story_v2: dict):
        """2. Verifica se o prompt define uma persona (ex: \"Você é um Product Manager\")."""
        system_prompt = bug_to_user_story_v2.get("system_prompt", "").lower()
        role_markers = [
            "você é",
            "voce e",
            "product manager",
            "analista de produto",
            "especialista",
        ]
        assert any(marker in system_prompt for marker in role_markers)

    def test_prompt_mentions_format(self, bug_to_user_story_v2: dict):
        """3. Verifica se o prompt exige formato Markdown ou User Story padrão."""
        text = (
            f"{bug_to_user_story_v2.get('system_prompt', '')}\n"
            f"{bug_to_user_story_v2.get('user_prompt', '')}"
        ).lower()
        format_markers = ["markdown", "user story", "como", "quero", "para"]
        assert any(marker in text for marker in format_markers)

    def test_prompt_has_few_shot_examples(self, bug_to_user_story_v2: dict):
        """4. Verifica se o prompt contém exemplos de entrada/saída (técnica Few-shot)."""
        text = (
            f"{bug_to_user_story_v2.get('system_prompt', '')}\n"
            f"{bug_to_user_story_v2.get('user_prompt', '')}"
        ).lower()
        assert "entrada" in text
        assert "saída" in text or "saida" in text or "few-shot" in text.lower()

    def test_prompt_no_todos(self, bug_to_user_story_v2: dict):
        """5. Garante que você não esqueceu nenhum [TODO] no texto."""
        raw_dump = yaml.dump(
            {"bug_to_user_story_v2": bug_to_user_story_v2},
            allow_unicode=True,
            default_flow_style=False,
        )
        assert "[TODO]" not in raw_dump

    def test_minimum_techniques(self, bug_to_user_story_v2: dict):
        """6. Verifica (através dos metadados do yaml) se pelo menos 2 técnicas foram listadas."""
        is_valid, errors = validate_prompt_structure(bug_to_user_story_v2)
        assert is_valid, f"Estrutura inválida: {errors}"
        assert "techniques_applied" in bug_to_user_story_v2
        assert isinstance(bug_to_user_story_v2["techniques_applied"], list)
        assert len(bug_to_user_story_v2["techniques_applied"]) >= 2


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
