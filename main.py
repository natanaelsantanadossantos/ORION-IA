from datetime import datetime

print("=" * 40)
print("ORION")
print("versão: 0.5")
print("Inteligência a serviço das pessoas.")
print("=" * 40)

while True:
    pergunta = input("\nVocê: ").strip()
    texto = pergunta.lower()

    if texto in ["sair", "exit", "fechar"]:
        print("ORION: Até logo!")
        break
    elif "ajuda" in texto or "comandos" in texto:
        print("ORION: Comandos disponíveis:")
        print("- oi / olá")
        print("- como esta")
        print("- nome")
        print("- objetivo")
        print("- hora")
        print("- data")
        print("- ajuda")
        print("- sair")
    elif "como esta" in texto or "como você está" in texto:
        print("ORION: Estou bem e pronto para evoluir com você.")
    elif "nome" in texto:
        print("ORION: Eu sou ORION.")
    elif "objetivo" in texto:
        print("ORION: Organizar conhecimento e ajudar pessoas.")
    elif "hora" in texto:
        agora = datetime.now()
        print(f"ORION: Agora são {agora.strftime('%H:%M:%S')}.")
    elif "data" in texto:
        hoje = datetime.now()
        print(f"ORION: Hoje é {hoje.strftime('%d/%m/%Y')}.")
    elif "oi" in texto or "olá" in texto or "ola" in texto:
        hora_atual = datetime.now().hour
        if hora_atual < 12:
            saudacao = "Bom dia"
        elif hora_atual < 18:
            saudacao = "Boa tarde"
        else:
            saudacao = "Boa noite"
        print(f"ORION: {saudacao}! Como posso te ajudar hoje?")
    else:
        print("ORION: Ainda estou aprendendo. Pode reformular?")