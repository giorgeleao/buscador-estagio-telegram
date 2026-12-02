import os
import time
from google import genai
from google.genai import types


def buscar_portal_estagio(empresa: str) -> str:
    if not os.environ.get("GEMINI_API_KEY"):
        return "Erro: configure a variável de ambiente GEMINI_API_KEY antes de rodar."

    client = genai.Client()
    prompt = f"""
    Encontre o link oficial e direto para inscrição em vagas de estágio,
    programa de estágio ou banco de talentos da empresa: {empresa} (Brasil).
    Retorne:
    1. Nome da plataforma de recrutamento (ex: Gupy, Workday, Greenhouse, Site Próprio).
    2. Link exato da página de inscrição ou carreiras.
    3. Observação curta se há programa de estágio ou banco de talentos aberto.
    Não invente URLs; use apenas links reais encontrados na busca.
    """

    for tentativa in range(2):
        try:
            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    tools=[{"google_search": {}}],
                    temperature=0.1,
                ),
            )
            return response.text or "Nenhum resultado retornado para essa empresa."
        except Exception as erro:
            mensagem = str(erro)
            if "429" in mensagem or "RESOURCE_EXHAUSTED" in mensagem:
                if tentativa == 0:
                    print("Limite temporário atingido (429). Aguardando 20 segundos...")
                    time.sleep(20)
                    continue
                return "Cota/limite da API excedido (429). Aguarde alguns minutos ou verifique seu plano no Google AI Studio."
            return f"Erro ao consultar a API: {erro}"


def main():
    print("=== Buscador de Portal de Estágio (digite 'sair' para encerrar) ===")
    while True:
        empresa = input("\nNome da empresa: ").strip()
        if not empresa:
            continue
        if empresa.lower() == "sair":
            break
        print("Buscando portal oficial...")
        resultado = buscar_portal_estagio(empresa)
        print("\n" + resultado)
        time.sleep(3)


if __name__ == "__main__":
    main()