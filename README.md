# 🔍 Buscador de Portais de Estágio com IA & Bot no Telegram

Agente em Python desenvolvido para agilizar a busca por páginas oficiais de recrutamento, programas de estágio e bancos de talentos de empresas no Brasil, evitando links quebrados por meio de busca em tempo real integrada à API do Google Gemini.

O projeto conta com duas interfaces de uso:
* **Terminal (`buscador_estagio.py`):** consulta interativa direta pelo console.
* **Telegram Bot (`bot_telegram.py`):** atendimento via chat para consultas rápidas pelo celular ou computador.

---

## 🛠️ Tecnologias Utilizadas

* **Python 3**
* **Google GenAI SDK (`google-genai`)** com **Google Search Grounding** (validação de URLs reais em tempo real)
* **pyTelegramBotAPI (`telebot`)** para integração com o Telegram
* **python-dotenv** para gerenciamento seguro de variáveis de ambiente

---

## 📂 Estrutura do Projeto

```text
├── bot_telegram.py       # Bot do Telegram para consultas via mensagem
├── buscador_estagio.py   # Versão interativa via terminal
├── requirements.txt      # Dependências do projeto
├── .env.example          # Modelo de configuração das chaves de API
└── .gitignore            # Bloqueio de arquivos sensíveis (.env e .venv)