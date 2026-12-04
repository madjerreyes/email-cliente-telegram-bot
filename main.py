from datetime import datetime
import json
import logging
import os
import time
from dotenv import load_dotenv
import schedule
from email_client import fetch_unread_client_emails
from telegram_client import format_client_alert, send_telegram_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def load_rules(filepath: str = "clients.json") -> tuple[list, list]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        clients = data.get("clientes", [])
        keywords = data.get("palavras_chave_assunto", [])
        if not isinstance(clients, list) or not isinstance(keywords, list):
            logging.warning("Formato invalido em %s.", filepath)
            return [], []
        return clients, keywords
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        logging.error("Erro ao carregar %s: %s", filepath, exc)
        return [], []


def run_check_job() -> None:
    # Executa apenas de segunda-feira (0) a sexta-feira (4)
    weekday = datetime.now().weekday()
    if weekday > 4:
        logging.info("Fim de semana detectado. Execucao ignorada (regra: seg-sex).")
        return

    load_dotenv()
    imap_server = os.getenv("IMAP_SERVER", "").strip()
    imap_port = int(os.getenv("IMAP_PORT", "993"))
    email_user = os.getenv("EMAIL_USER", "").strip()
    email_password = os.getenv("EMAIL_PASSWORD", "").strip()
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    telegram_chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if not all([imap_server, email_user, email_password, telegram_token, telegram_chat_id]):
        logging.error("Variaveis de ambiente obrigatorias ausentes. Verifique o arquivo .env.")
        return

    clients, subject_keywords = load_rules("clients.json")
    if not clients:
        logging.warning("Nenhum cliente configurado em clients.json.")
        return

    logging.info("Verificando e-mails nao lidos de clientes...")
    emails_found = fetch_unread_client_emails(
        server=imap_server,
        port=imap_port,
        user=email_user,
        password=email_password,
        clients_config=clients,
        subject_keywords=subject_keywords,
        mark_as_seen=True,
    )

    logging.info("E-mails de clientes encontrados: %d", len(emails_found))
    for item in emails_found:
        message = format_client_alert(item)
        sent = send_telegram_message(telegram_token, telegram_chat_id, message)
        if sent:
            logging.info("Alerta enviado no Telegram para o cliente: %s", item.get("cliente"))


def main() -> None:
    load_dotenv()
    interval_minutes = int(os.getenv("CHECK_INTERVAL_MINUTES", "15"))

    logging.info(
        "Automacao iniciada (segunda a sexta, a cada %d minuto(s)). Pressione Ctrl+C para sair.",
        interval_minutes,
    )
    run_check_job()
    schedule.every(interval_minutes).minutes.do(run_check_job)

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
