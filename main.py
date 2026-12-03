import argparse
import getpass
from datetime import datetime

from administrador import autenticar_administrador, cadastrar_no_terminal, ler_senha
from comandos import tratar_memoria
from interface import ativar_modulo
from internet import consultar_pagina, verificar_portal_internet
from memoria import ErroMemoria, obter_nome
from seguranca import normalizar, verificar_comando


def mostrar_cabecalho():
    print("=" * 48)
    print("ORION")
    print("versão 0.6.1 — Bellatrix")
    print("Inteligência a serviço das pessoas.")
    print("=" * 48)


def mostrar_ajuda():
    ativar_modulo("sistema")

    print("ORION: Comandos disponíveis:")
    print("- oi / olá")
    print("- como está")
    print("- nome")
    print("- meu nome é Natanael")
    print("- qual é meu nome / minha cidade / meu trabalho")
    print("- lembrar cidade São Paulo / corrigir trabalho Designer")
    print("- consultar memória / esquecer cidade")
    print("- objetivo")
    print("- hora")
    print("- data")
    print("- internet / ler página <URL>")
    print("- ajuda")
    print("- entrar admin / painel admin / sair admin")
    print("- sair")


def criar_saudacao():
    hora_atual = datetime.now().hour

    if hora_atual < 12:
        return "Bom dia"

    if hora_atual < 18:
        return "Boa tarde"

    return "Boa noite"


def executar_orion():
    mostrar_cabecalho()
    admin_autenticado = False

    while True:
        try:
            pergunta = input("\nVocê: ").strip()

            if not pergunta:
                print("ORION: Escreva uma pergunta ou comando.")
                continue

            texto = pergunta.lower()

            comando_seguro, mensagem = verificar_comando(texto)

            if not comando_seguro:
                ativar_modulo("segurança")
                print(f"ORION: {mensagem}")
                continue

            if texto in ["sair", "exit", "fechar"]:
                ativar_modulo("sistema")
                print("ORION: Até logo!")
                break

            comando = normalizar(pergunta)
            if comando == "entrar admin":
                try:
                    admin_autenticado = autenticar_administrador(ler_senha("Senha de administrador: "))
                except getpass.GetPassWarning:
                    admin_autenticado = False
                    print("ORION: Use um terminal com entrada oculta.")
                    continue
                if admin_autenticado:
                    print("ORION: Sessão administrativa iniciada.")
                else:
                    print("ORION: Acesso administrativo negado.")
                continue

            if comando == "sair admin":
                admin_autenticado = False
                print("ORION: Sessão administrativa encerrada.")
                continue

            if comando == "painel admin":
                if admin_autenticado:
                    print("ORION: Administrador autenticado neste terminal.")
                else:
                    print("ORION: Acesso negado. Use entrar admin.")
                continue

            palavras = pergunta.split(maxsplit=2)
            if len(palavras) >= 2 and normalizar(" ".join(palavras[:2])) == "ler pagina":
                ativar_modulo("internet")
                ativar_modulo("segurança")
                if len(palavras) == 2:
                    print("ORION: Use ler página <URL>.")
                else:
                    resultado = consultar_pagina(palavras[2], admin_autenticado=admin_autenticado)
                    print(f"ORION: {resultado}")
                continue

            if tratar_memoria(pergunta):
                continue

            elif "ajuda" in texto or "comandos" in texto:
                mostrar_ajuda()

            elif "como esta" in texto or "como você está" in texto:
                ativar_modulo("comunicação")
                print("ORION: Estou bem e pronto para evoluir com você.")

            elif texto == "nome" or "seu nome" in texto:
                ativar_modulo("identidade")
                print("ORION: Eu sou ORION, versão Bellatrix.")

            elif "objetivo" in texto:
                ativar_modulo("identidade")
                print(
                    "ORION: Organizar conhecimento, proteger o usuário "
                    "e ajudar pessoas a crescer."
                )

            elif "hora" in texto:
                ativar_modulo("tempo")

                agora = datetime.now()
                print(f"ORION: Agora são {agora.strftime('%H:%M:%S')}.")

            elif "data" in texto:
                ativar_modulo("tempo")

                hoje = datetime.now()
                print(f"ORION: Hoje é {hoje.strftime('%d/%m/%Y')}.")

            elif "internet" in texto or "pesquisar" in texto:
                ativar_modulo("internet")
                ativar_modulo("segurança")

                resultado = verificar_portal_internet()
                print(f"ORION: {resultado}")

            elif "oi" in texto or "olá" in texto or "ola" in texto:
                ativar_modulo("comunicação")

                saudacao = criar_saudacao()
                nome = obter_nome()

                if nome:
                    print(
                        f"ORION: {saudacao}, {nome}! "
                        "Como posso te ajudar hoje?"
                    )
                else:
                    print(f"ORION: {saudacao}! Como posso te ajudar hoje?")

            else:
                ativar_modulo("aprendizado")
                print("ORION: Ainda estou aprendendo. Pode reformular?")

        except ErroMemoria as erro:
            ativar_modulo("memória")
            print(f"ORION: {erro}")

        except EOFError:
            break

        except KeyboardInterrupt:
            print("\nORION: Encerramento solicitado. Até logo!")
            break

        except Exception as erro:
            ativar_modulo("segurança")
            print("ORION: Encontrei um erro, mas continuei funcionando.")
            print(f"Detalhes técnicos: {erro}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ORION IA")
    parser.add_argument(
        "--cadastrar-admin", action="store_true",
        help="cadastra o administrador pelo terminal privado",
    )
    if parser.parse_args().cadastrar_admin:
        raise SystemExit(cadastrar_no_terminal())
    executar_orion()
