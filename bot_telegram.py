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
    Encontre o link oficial e direto para inscrição em vagas de estágio,
    programa de estágio ou banco de talentos da empresa: {empresa} (Brasil).
    Retorne de forma limpa e direta para leitura no celular:
    1. Plataforma de recrutamento (ex: Gupy, Workday, Greenhouse, Site Próprio).
    2. Link exato da página de inscrição ou carreiras.
    3. Observação curta se há programa de estágio ou banco de talentos aberto.
    Não invente URLs; use apenas links reais encontrados na busca.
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
        return response.text or "Não encontrei um link oficial claro para essa empresa."
    except Exception as erro:
        if "429" in str(erro) or "RESOURCE_EXHAUSTED" in str(erro):
            return "⚠️ Limite da API do Gemini atingido no momento (Erro 429). Tente novamente em alguns minutos."
        return f"❌ Erro na busca: {erro}"


@bot.message_handler(commands=["start", "help"])
def boas_vindas(message):
    bot.reply_to(
        message,
        "Olá! Envie o nome de qualquer empresa (ex: EY Brasil, Banco do Brasil, Nubank) "
        "e eu busco o portal oficial de estágio ou banco de talentos para você."
    )


@bot.message_handler(func=lambda message: True)
def responder_empresa(message):
    empresa = message.text.strip()
    if not empresa:
        return

    msg_espera = bot.reply_to(message, f"🔍 Buscando portal de estágio para *{empresa}*...", parse_mode="Markdown")
    resultado = buscar_portal_estagio(empresa)

    bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=msg_espera.message_id,
        text=resultado,
        disable_web_page_preview=True
    )


if __name__ == "__main__":
    print("🤖 Bot rodando no Telegram! Pressione Ctrl+C no terminal para parar.")
    bot.infinity_polling()