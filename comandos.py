from interface import ativar_modulo
from memoria import CAMPOS, carregar_memoria, definir_dado, definir_nome, esquecer_dado
from seguranca import normalizar


def tratar_memoria(pergunta):
    palavras = pergunta.split()
    texto = normalizar(" ".join(palavras))
    comando, _, campo = texto.partition(" ")

    if texto in ("meu nome", "qual e meu nome"):
        comando, campo = "consultar", "nome"
    elif texto in ("minha cidade", "qual e minha cidade"):
        comando, campo = "consultar", "cidade"
    elif texto in ("meu trabalho", "qual e meu trabalho"):
        comando, campo = "consultar", "trabalho"
    elif texto.startswith("meu nome e "):
        ativar_modulo("memória")
        nome = " ".join(palavras[3:])
        if definir_nome(nome):
            print(f"ORION: Prazer, {nome}. Vou lembrar do seu nome.")
        else:
            print("ORION: Não consegui salvar seu nome.")
        return True

    if texto == "consultar memoria":
        ativar_modulo("memória")
        memoria = carregar_memoria()
        for chave in CAMPOS:
            print(f"ORION: {chave.capitalize()}: {memoria.get(chave) or 'não informado'}")
    elif comando == "consultar" and campo in CAMPOS:
        ativar_modulo("memória")
        valor = carregar_memoria().get(campo)
        if campo == "nome" and valor:
            print(f"ORION: Seu nome é {valor}.")
        else:
            print(f"ORION: {campo.capitalize()}: {valor or 'não informado'}")
    elif comando == "esquecer" and campo in CAMPOS:
        ativar_modulo("memória")
        if esquecer_dado(campo):
            print(f"ORION: Removi o dado de {campo} da memória.")
        else:
            print("ORION: Não consegui alterar a memória.")
    elif comando in ("lembrar", "corrigir"):
        ativar_modulo("memória")
        if len(palavras) < 3 or normalizar(palavras[1]) not in CAMPOS:
            print(f"ORION: Use {comando} nome|cidade|trabalho seguido do valor.")
        elif definir_dado(normalizar(palavras[1]), " ".join(palavras[2:])):
            print(f"ORION: Salvei {normalizar(palavras[1])} na memória.")
        else:
            print("ORION: Não consegui salvar esse dado.")
    else:
        return False
    return True
