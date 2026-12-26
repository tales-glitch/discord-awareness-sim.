# Simulador de conscientização sobre phishing (Discord-inspired)

Aplicação Flask para exercícios autorizados de conscientização. A interface é inspirada em cores de chat, mas não se apresenta como login oficial do Discord.

## Dados coletados
A aplicação registra somente:
- identificador aleatório da campanha;
- evento de visita;
- horário UTC do evento.

Não coleta IP, user-agent, localização, senha, token, cookie ou conteúdo digitado. Não há campos de login.

## Rodar localmente
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Defina uma senha administrativa e uma chave de sessão:
```bash
# PowerShell
$env:ADMIN_PASSWORD="uma-senha-forte"
$env:SECRET_KEY="uma-chave-longa-e-aleatoria"
python app.py
```
Abra http://127.0.0.1:5000/admin/login

## Publicar no Render
1. Crie um repositório GitHub e envie todos os arquivos desta pasta.
2. No Render, escolha **New + > Blueprint** e conecte o repositório.
3. O Render detectará `render.yaml`.
4. Preencha `ADMIN_PASSWORD` com uma senha forte quando solicitado.
5. Faça o deploy. Acesse `https://SEU-SERVICO.onrender.com/admin/login`.
6. Crie uma campanha no painel e copie o link gerado.

## Importante sobre armazenamento
O banco SQLite no disco local de um serviço gratuito pode ser perdido em reinicializações/redeploys e não é adequado para campanhas persistentes. Para uso real, configure um disco persistente ou migre para PostgreSQL. O plano gratuito e os recursos do Render podem mudar.

Use somente com autorização explícita dos participantes/organização e respeite as regras internas de privacidade e retenção de dados.
