from datetime import datetime

from interface import ativar_modulo
from internet import verificar_portal_internet
from memoria import definir_nome, obter_nome
from seguranca import verificar_comando


def mostrar_cabecalho():
    print("=" * 48)
    print("ORION")
    print("versão 0.6 — Bellatrix")
    print("Inteligência a serviço das pessoas.")
    print("=" * 48)


def mostrar_ajuda():
    ativar_modulo("sistema")

    print("ORION: Comandos disponíveis:")
    print("- oi / olá")
    print("- como está")
    print("- nome")
    print("- meu nome é Natanael")
    print("- qual é meu nome")
    print("- objetivo")
    print("- hora")
    print("- data")
    print("- internet")
    print("- ajuda")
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

            elif texto.startswith("meu nome é "):
                ativar_modulo("memória")

                nome = pergunta[11:].strip()

                if definir_nome(nome):
                    print(f"ORION: Prazer, {nome}. Vou lembrar do seu nome.")
                else:
                    print("ORION: Não consegui identificar seu nome.")

            elif texto.startswith("meu nome e "):
                ativar_modulo("memória")

                nome = pergunta[11:].strip()

                if definir_nome(nome):
                    print(f"ORION: Prazer, {nome}. Vou lembrar do seu nome.")
                else:
                    print("ORION: Não consegui identificar seu nome.")

            elif "qual é meu nome" in texto or "qual e meu nome" in texto:
                ativar_modulo("memória")

                nome = obter_nome()

                if nome:
                    print(f"ORION: Seu nome é {nome}.")
                else:
                    print(
                        "ORION: Ainda não sei seu nome. "
                        "Diga: meu nome é Natanael."
                    )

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

        except KeyboardInterrupt:
            print("\nORION: Encerramento solicitado. Até logo!")
            break

        except Exception as erro:
            ativar_modulo("segurança")
            print("ORION: Encontrei um erro, mas continuei funcionando.")
            print(f"Detalhes técnicos: {erro}")


if __name__ == "__main__":
    executar_orion()