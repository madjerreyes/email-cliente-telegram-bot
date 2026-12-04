import email
from email.header import decode_header
import imaplib
import logging
from typing import Any, Dict, List
import unicodedata


def _normalize_text(text: str) -> str:
    """Remove acentos e converte para minusculas para comparacao flexivel."""
    nfkd = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _decode_mime_words(value: str | None) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return "".join(decoded).strip()


def _extract_body_preview(msg: email.message.Message, max_chars: int = 240) -> str:
    body_text = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            disposition = str(part.get("Content-Disposition") or "")
            if content_type == "text/plain" and "attachment" not in disposition.lower():
                payload = part.get_payload(decode=True)
                if payload:
                    charset = part.get_content_charset() or "utf-8"
                    body_text = payload.decode(charset, errors="replace")
                    break
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            body_text = payload.decode(charset, errors="replace")

    cleaned = " ".join(body_text.split())
    if len(cleaned) > max_chars:
        return cleaned[:max_chars].rstrip() + "..."
    return cleaned or "(Sem conteudo de texto simples)"


def fetch_unread_client_emails(
    server: str,
    port: int,
    user: str,
    password: str,
    clients_config: List[Dict[str, Any]],
    subject_keywords: List[str],
    mark_as_seen: bool = True,
) -> List[Dict[str, str]]:
    """Conecta via IMAPS, busca e-mails nao lidos e filtra por cliente e assunto."""
    matches: List[Dict[str, str]] = []
    mail = None
    normalized_keywords = [_normalize_text(kw) for kw in subject_keywords if kw.strip()]

    try:
        mail = imaplib.IMAP4_SSL(server, port, timeout=15)
        mail.login(user, password)
        status, _ = mail.select("INBOX")
        if status != "OK":
            logging.error("Nao foi possivel selecionar a caixa INBOX.")
            return matches

        status, data = mail.search(None, "UNSEEN")
        if status != "OK" or not data or not data[0]:
            return matches

        msg_ids = data[0].split()
        for msg_id in msg_ids:
            try:
                res, msg_data = mail.fetch(msg_id, "(RFC822)")
                if res != "OK" or not msg_data:
                    continue

                raw_email = None
                for item in msg_data:
                    if isinstance(item, tuple) and len(item) > 1:
                        raw_email = item[1]
                        break

                if not raw_email:
                    continue

                msg = email.message_from_bytes(raw_email)
                from_raw = _decode_mime_words(msg.get("From"))
                subject = _decode_mime_words(msg.get("Subject")) or "(Sem assunto)"
                date_str = _decode_mime_words(msg.get("Date"))

                from_norm = _normalize_text(from_raw)
                subject_norm = _normalize_text(subject)

                matched_client = None
                for client in clients_config:
                    identificadores = [_normalize_text(i) for i in client.get("identificadores", [])]
                    if any(ident in from_norm for ident in identificadores):
                        matched_client = client
                        break

                if not matched_client:
                    continue

                matched_tags = [
                    kw for kw, kw_norm in zip(subject_keywords, normalized_keywords)
                    if kw_norm in subject_norm
                ]

                if normalized_keywords and not matched_tags:
                    continue

                matches.append({
                    "cliente": matched_client.get("nome", "Cliente"),
                    "prioridade": matched_client.get("prioridade", "NORMAL"),
                    "tags": ", ".join(matched_tags) if matched_tags else "Geral",
                    "remetente": from_raw,
                    "assunto": subject,
                    "data": date_str,
                    "resumo": _extract_body_preview(msg),
                })

                if mark_as_seen:
                    mail.store(msg_id, "+FLAGS", "\\Seen")

            except Exception as exc:
                logging.warning("Falha ao processar mensagem ID %s: %s", msg_id, exc)

    except imaplib.IMAP4.error as exc:
        logging.error("Erro de autenticacao/protocolo IMAP: %s", exc)
    except OSError as exc:
        logging.error("Erro de rede ao conectar ao servidor IMAP: %s", exc)
    except Exception as exc:
        logging.error("Erro inesperado na leitura de e-mails: %s", exc)
    finally:
        if mail is not None:
            try:
                mail.logout()
            except Exception:
                pass

    return matches
