import os
import telebot
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Carrega as chaves do arquivo .env automaticamente
load_dotenv()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise ValueError("Preencha TELEGRAM_TOKEN e GEMINI_API_KEY no arquivo .env antes de rodar.")

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = genai.Client()


def buscar_portal_estagio(empresa: str) -> str:
    prompt = f"""
    Pesquise o portal oficial de carreiras, programa de estágio ou banco de talentos da empresa: "{empresa}" (no Brasil).
    
    Regras obrigatórias de resposta:
    - Se encontrar o link oficial: responda exatamente neste modelo:
      O site de carreira é: [LINK_EXATO]
      Plataforma: [Ex: Gupy, Workday, Greenhouse, Site Próprio]
      Status: [Ex: Banco de talentos aberto / Programa de estágio ativo / Página geral de carreiras]
      
    - Se NÃO encontrar um site oficial de carreiras ou inscrição de estágio confiável para essa empresa: responda APENAS:
      Não encontrei o site de carreiras oficial para "{empresa}". Tente verificar o nome completo da empresa ou buscar diretamente no LinkedIn / Gupy.

    Nunca invente URLs. Use estritamente links reais encontrados na busca do Google.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                tools=[{"google_search": {}}],
                temperature=0.1,
            ),
        )
        return response.text or f'Não encontrei o site de carreiras oficial para "{empresa}".'
    except Exception as erro:
        if "429" in str(erro) or "RESOURCE_EXHAUSTED" in str(erro):
            return "⚠️ Limite da API atingido no momento. Aguarde alguns instantes e tente novamente."
        return f"❌ Erro ao buscar o site: {erro}"


@bot.message_handler(commands=["start", "help"])
def boas_vindas(message):
    bot.reply_to(
        message,
        "Olá! Digite o nome da empresa que você quer se candidatar (ex: EY Brasil, Banco do Brasil, Nubank):"
    )


@bot.message_handler(func=lambda message: True)
def responder_empresa(message):
    empresa = message.text.strip()
    if not empresa:
        return

    msg_espera = bot.reply_to(
        message,
        f"🔍 Procurando o site de carreira de *{empresa}*...",
        parse_mode="Markdown"
    )
    resultado = buscar_portal_estagio(empresa)

    texto_final = f"{resultado}\n\nDigite o nome de outra empresa quando quiser:"

    bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=msg_espera.message_id,
        text=texto_final,
        disable_web_page_preview=True
    )


if __name__ == "__main__":
    print("🤖 Bot rodando no Telegram! Pressione Ctrl+C no terminal para parar.")
    bot.infinity_polling()