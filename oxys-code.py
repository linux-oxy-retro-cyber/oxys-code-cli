#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MIT License

Copyright (c) 2026 Gabriel

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import os
import sys
import json
import subprocess
import re
import urllib.request
import urllib.parse
import urllib.error


# --- PALETA DE CORES ---
GREEN = "\033[1;32m"
CYAN = "\033[1;36m"
YELLOW = "\033[1;33m"
RED = "\033[1;31m"
RESET = "\033[0m"
BOLD = "\033[1m"


def show_banner():
    os.system('clear' if os.name != 'nt' else 'cls')
    print(f"{GREEN}")
    print("==================================================================")
    print("  ██████╗ ██╗  ██╗██╗   ██╗███████╗    ██████╗ ██████╗ ██████╗ ███████╗")
    print(" ██╔═══██╗╚██╗██╔╝╚██╗ ██╔╝██╔════╝   ██╔═══██╗██╔═══██╗██╔══██╗██╔════╝")
    print(" ██║   ██║ ╚███╔╝  ╚████╔╝ ███████╗   ██║   ██║██║   ██║██║  ██║█████╗  ")
    print(" ██║   ██║ ██╔██╗   ╚██╔╝  ╚════██║   ██║   ██║██║   ██║██║  ██║██╔══╝  ")
    print(" ╚██████╔╝██╔╝ ██╗   ██║   ███████║   ╚██████╔╝╚██████╔╝██████╔╝███████║")
    print("  ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝    ╚═════╝  ╚═════╝ ╚═════╝ ╚══════╝")
    print("==================================================================")
    print("             ASSISTENTE TÁTICO & AGENTE DE TERMINAL v1.0          ")
    print("==================================================================")
    print(" [!] Licença MIT - Uso sob sua própria responsabilidade")
    print(" [!] Execução e Controle Total do Terminal Linux")
    print("==================================================================")
    print(f"{RESET}\n")


def setup_environment():
    base_dir = os.getcwd()
    lib_dir = os.path.join(base_dir, "bibliotecas")
    if not os.path.exists(lib_dir):
        os.makedirs(lib_dir)

    proj_dir = os.path.join(base_dir, "projetos")
    if not os.path.exists(proj_dir):
        os.makedirs(proj_dir)

    index_file = os.path.join(proj_dir, "index.json")
    if not os.path.exists(index_file):
        initial_data = {
            "descricao": "Mapeamento de projetos criados pelo OXY-CODE",
            "projetos": []
        }
        with open(index_file, "w", encoding="utf-8") as f:
            json.dump(initial_data, f, indent=4, ensure_ascii=False)


def is_command_safe(cmd):
    cmd_clean = cmd.strip()
    forbidden_patterns = [
        r"rm\s+-rf\s+/",
        r"rm\s+-fr\s+/",
        r"rm\s+-r\s+/",
        r"rm\s+-f\s+/",
        r"mkfs",
        r"dd\s+if=.*of=/dev/sd",
        r">\s*/dev/sd"
    ]
    for pattern in forbidden_patterns:
        if re.search(pattern, cmd_clean):
            return False
    return True


def execute_command(cmd):
    if not is_command_safe(cmd):
        print(f"{RED}[BLOQUEADO] Comando perigoso detectado! Operação cancelada.{RESET}")
        return "Comando bloqueado por motivos de segurança."

    print(f"\n{YELLOW}--------------------------------------------------{RESET}")
    print(f"{BOLD}A IA deseja executar o seguinte comando:{RESET}")
    print(f"{CYAN}$ {cmd}{RESET}")
    print(f"{YELLOW}--------------------------------------------------{RESET}")
    
    confirm = input(f"{BOLD}Permitir execução? (Y/N): {RESET}").strip().lower()
    
    if confirm == 'y':
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, check=False)
            output = result.stdout if result.stdout else result.stderr
            print(f"\n{GREEN}[SAÍDA DO COMANDO]:{RESET}\n{output}")
            return output
        except Exception as e:
            err = f"Erro ao executar o comando: {str(e)}"
            print(f"{RED}{err}{RESET}")
            return err
    else:
        print(f"{RED}[CANCELADO] Execução rejeitada pelo usuário.{RESET}")
        return "Execução cancelada pelo usuário."


def format_error(http_code, raw_message=""):
    """Traduz códigos de erro brutos em explicações simples em português."""
    if http_code == 400:
        return (
            f"{RED}[ERRO 400]: Sua API Key é inválida ou foi colada com erro.{RESET}\n"
            "➜ Solução: Verifique a chave no Google AI Studio (aistudio.google.com) e tente novamente."
        )
    elif http_code == 404:
        return (
            f"{RED}[ERRO 404]: O modelo de IA solicitado não existe mais nesse servidor do Google.{RESET}\n"
            "➜ Solução: O script tentará ajustar a rota automaticamente."
        )
    elif http_code == 429:
        return (
            f"{RED}[ERRO 429]: Limite de requisições atingido (Cota Temporária Excedida).{RESET}\n"
            "➜ Solução: Aguarde cerca de 1 minuto para o Google liberar novas requisições gratuitas."
        )
    else:
        return f"{RED}[ERRO HTTP {http_code}]: Falha na comunicação com os servidores do Google.{RESET}"


class GoogleAIEngine:
    def __init__(self, api_key):
        self.api_key = api_key.strip()
        self.working_model = None

    def test_and_find_working_model(self):
        """Testa modelos candidatos automaticamente assim que a chave é inserida."""
        candidate_models = [
            "gemini-2.5-flash",
            "gemini-2.0-flash",
            "gemini-1.5-flash-latest",
            "gemini-1.5-flash",
            "gemini-1.5-pro"
        ]

        print(f"{YELLOW}[+] Testando API Key e buscando modelo compatível no Google...{RESET}")

        for model in candidate_models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.api_key}"
            payload = {"contents": [{"parts": [{"text": "ping"}]}]}
            data = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})

            try:
                with urllib.request.urlopen(req) as response:
                    if response.status == 200:
                        self.working_model = model
                        print(f"{GREEN}[✓] Teste concluído com sucesso! Modelo ativo: {model}{RESET}\n")
                        return True
            except urllib.error.HTTPError as e:
                # Se for 400 (chave inválida), não adianta testar outros modelos
                if e.code == 400:
                    print(format_error(400))
                    return False
                # Se for 429 (cota), informa e para
                elif e.code == 429:
                    print(format_error(429))
                    return False
                # Se for 404, continua tentando o próximo modelo da lista
                continue
            except Exception:
                continue

        print(f"{RED}[X] Nenhum modelo respondeu com sucesso. Verifique se sua API Key tem acesso liberado.{RESET}")
        return False

    def ask(self, prompt, system_instruction=""):
        if not self.working_model:
            return f"{RED}Nenhum modelo ativo configurado.{RESET}"

        full_prompt = f"{system_instruction}\n\nUsuário: {prompt}"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.working_model}:generateContent?key={self.api_key}"
        
        payload = {
            "contents": [
                {
                    "parts": [{"text": full_prompt}]
                }
            ]
        }

        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})

        try:
            with urllib.request.urlopen(req) as response:
                res_data = json.loads(response.read().decode('utf-8'))
                candidates = res_data.get('candidates', [])
                if candidates:
                    parts = candidates[0].get('content', {}).get('parts', [])
                    if parts:
                        return parts[0].get('text', '')
                return "Resposta vazia do servidor."
        except urllib.error.HTTPError as e:
            return format_error(e.code)
        except Exception as e:
            return f"{RED}[ERRO DE CONEXÃO]:{RESET} Não foi possível conectar ao servidor: {str(e)}"


def review_code_mode(ai):
    print(f"\n{CYAN}=== MODO DE REVISÃO DE CÓDIGO ==={RESET}")
    path = input("Digite o caminho do arquivo para revisar (ou cole o código): ").strip()
    
    code_content = ""
    if os.path.exists(path) and os.path.isfile(path):
        with open(path, 'r', encoding='utf-8') as f:
            code_content = f.read()
    else:
        code_content = path

    if not code_content:
        print(f"{RED}Nenhum código fornecido.{RESET}")
        return

    prompt = f"Analise o seguinte código e forneça um veredito técnico:\n\n```\n{code_content}\n```"
    sys_prompt = "Você é um auditor de código sênior especialista em Linux, Python e C."
    
    print(f"\n{YELLOW}[Analisando código...]{RESET}\n")
    veredito = ai.ask(prompt, sys_prompt)
    print(f"{GREEN}=== VEREDITO DA REVISÃO ==={RESET}\n")
    print(veredito)


def main():
    setup_environment()
    show_banner()

    api_key = input("Cole a sua API Key do Google: ").strip()
    
    if not api_key:
        print(f"{RED}API Key não informada. Encerrando...{RESET}")
        sys.exit(1)

    ai = GoogleAIEngine(api_key)

    # Executa o teste automático imediatamente
    if not ai.test_and_find_working_model():
        sys.exit(1)

    system_instruction = (
        "Você é um agente interativo de terminal Linux de elite estilo OXY-CODE. "
        "Você pode sugerir comandos no terminal para responder aos pedidos do usuário. "
        "Sempre que quiser executar um comando no Linux, inclua no final da mensagem o JSON: "
        "{\"cmd\": \"seu_comando_aqui\"}. Nunca tente apagar diretórios raiz do sistema."
    )

    print(f"{GREEN}OXY-CODE pronto para uso! Digite 'sair' para fechar ou 'revisar' para auditoria de código.{RESET}\n")

    while True:
        try:
            user_input = input(f"{BOLD}{CYAN}OXY-CODE>{RESET} ").strip()
            
            if not user_input:
                continue

            if user_input.lower() in ['sair', 'exit', 'quit']:
                print(f"{GREEN}Saindo do OXY-CODE... Até mais!{RESET}")
                break

            if user_input.lower() == 'revisar':
                review_code_mode(ai)
                continue

            response = ai.ask(user_input, system_instruction)
            print(f"\n{BOLD}Resposta:{RESET}\n{response}\n")

            json_match = re.search(r'\{\s*"cmd"\s*:\s*".*?"\s*\}', response, re.DOTALL)
            if json_match:
                try:
                    cmd_data = json.loads(json_match.group(0))
                    cmd_to_run = cmd_data.get("cmd")
                    if cmd_to_run:
                        execute_command(cmd_to_run)
                except Exception:
                    pass

        except KeyboardInterrupt:
            print(f"\n{RED}Operação interrompida.{RESET}")
            break

if __name__ == "__main__":
    main()
