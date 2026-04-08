import aiohttp
from typing import Dict, Any

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"


async def analyze_error_with_ai(
    statement: str,
    alternatives: Dict[str, str],
    correct_answer: str,
    user_answer: str,
    discipline: str,
) -> str:
    prompt = f"""Analise a questão abaixo e identifique o padrão da pegadinha da banca Cebraspe. 
Seja objetivo e conciso (máximo 2 frases).

Disciplina: {discipline}
Enunciado: {statement}
Alternativas: {alternatives}
Resposta Correta: {correct_answer}
Resposta do Candidato: {user_answer}

Padrão identificado:"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3, "max_tokens": 150},
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OLLAMA_URL, json=payload, timeout=aiohttp.ClientTimeout(total=30)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("response", "Padrão não identificado")
                else:
                    return "Erro ao analisar com IA"
    except Exception as e:
        return f"Erro de conexão: {str(e)}"


async def generate_question_summary(
    statement: str, alternatives: Dict[str, str]
) -> str:
    prompt = f"""Resuma o tema central desta questão em uma frase curta (máximo 10 palavras):

Enunciado: {statement}
Alternativas: {alternatives}

Resumo:"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3, "max_tokens": 50},
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OLLAMA_URL, json=payload, timeout=aiohttp.ClientTimeout(total=15)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("response", "").strip()
                else:
                    return ""
    except Exception:
        return ""


async def get_study_tip(question_statement: str, correct_answer: str) -> str:
    prompt = f"""Dê uma dica de estudo objetiva sobre o tema desta questão (máximo 1 frase):

Enunciado: {question_statement}
Resposta Correta: {correct_answer}

Dica:"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3, "max_tokens": 80},
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OLLAMA_URL, json=payload, timeout=aiohttp.ClientTimeout(total=15)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return result.get("response", "").strip()
                else:
                    return ""
    except Exception:
        return ""
