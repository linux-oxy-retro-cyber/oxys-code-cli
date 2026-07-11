
# 🚀 OXY-CODE — Assistente Tático & Agente de Terminal v1.0

O **OXY-CODE** é um agente de terminal interativo para Linux alimentado pela API do Google Gemini. Ele permite interagir diretamente com IA no terminal, executar comandos no sistema com confirmação de segurança e realizar auditoria/revisão de código.

---

## ⚡ Destaques & Funcionalidades

- 🔍 **Detecção Automática de Modelos:** Testa e seleciona automaticamente o modelo ativo compatível na tua conta Google (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-flash`, etc.).
- 🛡️ **Execução Segura de Comandos:** Identifica sugestões de comandos e solicita confirmação explícita (`Y/N`) antes de executar no terminal. Bloqueia comandos destrutivos perigosos (ex: `rm -rf /`).
- 🛠️ **Modo de Revisão de Código:** Analisa ficheiros ou trechos de código para encontrar erros, gargalos de performance e sugestões de melhoria.
- 💬 **Mensagens de Erro Amigáveis:** Traduz códigos HTTP e erros de cota/chave em explicações claras em português.
- 🐍 **Dependências Zero:** Funciona usando apenas bibliotecas padrão do Python 3 (`urllib`, `json`, `subprocess`, etc.).

---

## 📋 Pré-requisitos

- Sistema Operativo **Linux**
- **Python 3.6** ou superior
- Uma chave de API do Google Gemini ([Obter chave no Google AI Studio](https://aistudio.google.com/))

---
