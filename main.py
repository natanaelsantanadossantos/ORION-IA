print("=" * 40)
print("ORION")
print("versão: 0.2 - Genesis")
print("Inteligência a serviço das pessoas.")
print("=" * 40)

while True:
    pergunta = input("\nVocê: ").strip()
    texto = pergunta.lower()

    if texto in ["sair", "exit", "fechar"]:
        print("ORION: Até logo!")
        break

    if "como esta" in texto or "como você está" in texto:
        print("ORION: Estou bem e pronto para evoluir com você.")
    elif "nome" in texto:
        print("ORION: Eu sou ORION.")
    elif "objetivo" in texto:
        print("ORION: Organizar conhecimento e ajudar pessoas.")
    else:
        print("ORION: Ainda estou aprendendo. Pode reformular?")
        