import argparse
import getpass
import sqlite3
from datetime import datetime

from administrador import (
    autenticar_administrador, cadastrar_no_terminal, ler_senha, versao_credencial,
)
from clima import consultar_clima
from comandos import mostrar_lembretes, tratar_agenda, tratar_memoria, tratar_tarefas
from consultas import consultar_hora, responder_consulta
from interface import ativar_modulo, mostrar_constelacao
from internet import consultar_pagina, estado_leitura, verificar_portal_internet
from memoria import ErroMemoria, migrar_memoria, obter_nome
from pesquisa import pesquisar
from seguranca import normalizar, verificar_comando


def mostrar_cabecalho():
    print("=" * 48)
    print("ORION")
    print("versão 1.0.0")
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
    print("- internet / ler página <URL> / clima / pesquisar <tema>")
    print("- tarefas / tarefa criar Revisar roteiro")
    print("- tarefa editar 1 Novo título / tarefa concluir 1 / tarefa excluir 1")
    print("- tarefa prazo 1 2026-12-10 / tarefa prioridade 1 alta")
    print("- agenda / agenda criar 2026-12-10 19:30 Gravar podcast")
    print("- agenda cancelar 1 / agenda lembrete 1 30 / agenda lembretes / agenda visto 1")
    print("- ajuda / constelação")
    print("- perguntar <consulta>, com modelo local configurado")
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
    mostrar_lembretes(ao_iniciar=True)
    admin_autenticado = False
    credencial_da_sessao = None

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

            if admin_autenticado and credencial_da_sessao != versao_credencial():
                admin_autenticado = False
                print("ORION: A credencial mudou. Entre como administrador novamente.")
            comando = normalizar(pergunta)
            if comando == "entrar admin":
                try:
                    senha = ler_senha("Senha de administrador: ")
                    credencial_da_sessao = versao_credencial()
                    admin_autenticado = autenticar_administrador(senha)
                    del senha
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

            # Teclados móveis podem inserir separadores invisíveis ao colar.
            entrada_pesquisa = pergunta.replace("\u200b", " ").replace("\ufeff", "").strip()
            palavras_pesquisa = entrada_pesquisa.split(maxsplit=1)
            if palavras_pesquisa and normalizar(palavras_pesquisa[0]).rstrip(":") == "pesquisar":
                ativar_modulo("internet")
                tema = palavras_pesquisa[1] if len(palavras_pesquisa) == 2 else ""
                print(f"ORION: {pesquisar(tema, admin_autenticado=admin_autenticado)}")
                continue

            if comando == "clima":
                ativar_modulo("clima")
                print(f"ORION: {consultar_clima(admin_autenticado=admin_autenticado)}")
                continue

            if comando == "constelacao":
                mostrar_constelacao(
                    estado_leitura(admin_autenticado=admin_autenticado), admin_autenticado
                )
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

            consulta = responder_consulta(pergunta, admin_autenticado=admin_autenticado)
            if consulta is not None:
                modulo, resultado = consulta
                ativar_modulo(modulo)
                for linha in resultado.splitlines():
                    print(f"ORION: {linha}")
                continue

            if tratar_memoria(pergunta) or tratar_tarefas(pergunta) or tratar_agenda(pergunta):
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

                print(f"ORION: {consultar_hora()}")

            elif "data" in texto:
                ativar_modulo("tempo")

                hoje = datetime.now()
                print(f"ORION: Hoje é {hoje.strftime('%d/%m/%Y')}.")

            elif comando == "internet":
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

        except (OSError, sqlite3.Error, ValueError):
            print("ORION: Não consegui concluir a consulta ou abrir os dados locais.")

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
    operacoes = parser.add_mutually_exclusive_group()
    operacoes.add_argument(
        "--cadastrar-admin", action="store_true",
        help="cadastra o administrador pelo terminal privado",
    )
    operacoes.add_argument(
        "--redefinir-admin", action="store_true",
        help="troca a senha do administrador no terminal privado",
    )
    operacoes.add_argument(
        "--migrar-memoria", action="store_true",
        help="migra a memória JSON para SQLite mantendo o original",
    )
    argumentos = parser.parse_args()
    if argumentos.migrar_memoria:
        try:
            migrada = migrar_memoria()
        except ErroMemoria as erro:
            parser.exit(1, f"ORION: {erro}\n")
        print("ORION: Memória migrada." if migrada else "ORION: A memória já usa SQLite.")
        raise SystemExit(0)
    if argumentos.cadastrar_admin or argumentos.redefinir_admin:
        raise SystemExit(cadastrar_no_terminal(redefinir=argumentos.redefinir_admin))
    executar_orion()
