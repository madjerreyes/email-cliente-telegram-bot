import logging
from typing import Dict
import requests


def format_client_alert(item: Dict[str, str]) -> str:
    priority = item.get("prioridade", "NORMAL").upper()
    badge = "🔴 ALTA" if priority == "ALTA" else "🟢 NORMAL"
    return (
        f"📩 *Novo E-mail de Cliente*\n"
        f"*Cliente:* {item.get('cliente')}\n"
        f"*Categoria:* `{item.get('tags')}`\n"
        f"*Prioridade:* {badge}\n"
        f"*De:* `{item.get('remetente')}`\n"
        f"*Assunto:* {item.get('assunto')}\n"
        f"*Resumo:* {item.get('resumo')}"
    )


def send_telegram_message(token: str, chat_id: str, text: str) -> bool:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code != 200:
            logging.error(
                "Telegram retornou HTTP %s: %s",
                response.status_code,
                response.text[:200],
            )
            return False
        data = response.json()
        if not data.get("ok"):
            logging.error("Falha na resposta da API do Telegram: %s", data)
            return False
        return True
    except requests.Timeout:
        logging.error("Timeout ao enviar mensagem para o Telegram.")
        return False
    except requests.RequestException as exc:
        logging.error("Erro de rede ao chamar API do Telegram: %s", exc)
        return False
