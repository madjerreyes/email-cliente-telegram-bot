# Monitoramento Automatizado de E-mails de Clientes via Telegram

Projeto desenvolvido para a disciplina de **Automação e Programabilidade em Redes** (Unisenac Pelotas — Prof. Me. Wagner Loch).

---

## 1. Sobre o Projeto e Problema Resolvido

No cotidiano operacional e comercial, mensagens críticas de clientes estratégicos (**Yara Brasil**, **Bunge Alimentos** e **Bianchini SA**) relacionadas a cotações, pedidos, notas fiscais, cargas e pagamentos precisam de resposta rápida. Verificar manualmente a caixa de entrada ao longo do dia gera interrupções constantes e risco de atraso no atendimento.

Esta solução automatiza a triagem de segunda a sexta-feira: conecta-se via **IMAPS** à caixa de entrada, identifica e-mails não lidos provenientes dos clientes cadastrados que contenham palavras-chave operacionais no assunto, extrai um resumo estruturado e dispara um alerta imediato no **Telegram** (`@Madjer_Reyes`).

---

## 2. Arquitetura e Fluxo de Funcionamento

```text
[Agendador Seg-Sex (schedule / Task Scheduler)]
                     │
                     ▼
        [Servidor de E-mail (IMAPS:993)]
       Busca mensagens não lidas (UNSEEN)
                     │
                     ▼
   [Motor de Filtragem & Transformação (Python)]
   1. Valida remetente contra clients.json
   2. Normaliza acentos e filtra assunto por tags
   3. Extrai remetente, assunto, tags e resumo
                     │
                     ▼
        [Telegram Bot API (HTTPS POST)]
     Envia alerta formatado em Markdown
```

---

## 3. Tecnologias e APIs Utilizadas

* **Linguagem:** Python 3.10+
* **Bibliotecas:**
  * `imaplib` e `email` (biblioteca padrão Python para leitura segura via IMAPS e decodificação MIME)
  * `unicodedata` e `json` (normalização textual e leitura de regras estruturadas)
  * `requests` (requisições HTTP POST para a API REST do Telegram)
  * `python-dotenv` (gerenciamento seguro de credenciais via variáveis de ambiente)
  * `schedule` (agendamento periódico de tarefas)
* **Protocolos e Serviços:** IMAPS (TCP/993), HTTPS/REST, Telegram Bot API.

---

## 4. Pré-requisitos e Como Executar (Windows 10)

### Pré-requisitos
* Python 3.10 ou superior instalado no Windows 10 (com opção *Add Python to PATH* marcada).
* Conta de e-mail com acesso IMAP habilitado (no Gmail, utilize uma **Senha de App**).
* Um Bot criado no Telegram via `@BotFather` e o `TELEGRAM_CHAT_ID` correspondente.

### Passo a passo

1. **Clone o repositório:**
   ```powershell
   git clone https://github.com/SEU_USUARIO/email-cliente-telegram-bot.git
   cd email-cliente-telegram-bot
   ```

2. **Configure as variáveis de ambiente:**
   Copie o arquivo `.env.example` para `.env` e preencha suas credenciais reais:
   ```powershell
   copy .env.example .env
   ```

3. **Crie o ambiente virtual e instale as dependências:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
   *(Alternativamente, basta dar um duplo clique no arquivo `executar_bot.bat` no Windows 10).*

4. **Execute a automação:**
   ```powershell
   python main.py
   ```

---

## 5. Demonstração (Resultados)

Exemplo de alerta recebido automaticamente no Telegram quando um e-mail correspondente chega na caixa de entrada:

```text
📩 Novo E-mail de Cliente
Cliente: Bunge Alimentos
Categoria: cotação, carga
Prioridade: 🔴 ALTA
De: logistica@bunge.com
Assunto: Cotação de carga - Embarque semanal
Resumo: Prezados, solicitamos cotação atualizada para transporte de carga...
```

*(Adicione aqui um print do terminal em execução e da notificação recebida no seu Telegram antes da entrega final).*

---

## 6. Melhorias Futuras (Roadmap)

* **Persistência em Banco de Dados (SQLite):** Registrar histórico de e-mails processados por `Message-ID` para evitar duplicidades sem depender apenas da flag `\Seen` do IMAP.
* **Resumo Inteligente com LLM:** Integrar uma API de IA para classificar urgência e gerar resumos executivos de e-mails extensos ou anexos PDF.
* **Relatório Diário Consolidado:** Enviar um resumo às 17h30 de sexta-feira com o total de solicitações recebidas por cliente na semana.
