# Orion IA v1.0 — Conferência no celular

## Atualizar o Codespace

Use o **mesmo Codespace** em que você cadastrou o administrador para
reaproveitar sua senha e seus dados locais. Se o painel estiver rodando,
pare-o com **Ctrl+C**. Se estiver no prompt `Você:`, use `sair`.

No terminal, ao lado do `$`, execute um comando por vez:

```bash
git fetch origin --tags
git switch --detach v1.0.0
git describe --tags --exact-match
python3 orion_web.py
```

O terceiro comando deve mostrar `v1.0.0`. Deixe o servidor rodando. Abra
**Portas → 3000 → Abrir no navegador**, mantendo a visibilidade **Privada**.

## O que conferir

- [ ] **Painel e login.** Entre com sua senha de administrador. Veja se o
  painel mostra a memória, as tarefas e a agenda desse Codespace.
- [ ] **Memória.** Consulte `qual é meu nome` no painel. Se quiser testar
  gravação, cadastre um campo que esteja vazio e atualize a página.
- [ ] **Voz.** Faça uma consulta, toque em **Ouvir resposta** e confirme que
  escutou. Use **Ditar pelo navegador** ou **Ditar comando**, fale
  «quais são minhas tarefas» e confira o texto antes de tocar em **Consultar**.
- [ ] **Tarefas.** Crie uma tarefa de teste, defina prazo e prioridade,
  atualize a página e confirme que os dados continuam lá. Conclua a tarefa.
- [ ] **Agenda e lembretes.** Crie um compromisso de teste que aconteça nos
  próximos minutos. Salve um lembrete com antecedência maior que esse intervalo.
  Atualize a página, marque o lembrete como visto e confirme que o compromisso
  continua na agenda. Você pode cancelar o compromisso de teste depois.
- [ ] **Rede.** Abra um novo terminal, mantendo o painel rodando. Execute
  `ORION_PORTAL_LEITURA=1 python3 main.py`, digite `entrar admin` no prompt
  `Você:` e teste um comando por vez:
  - `pesquisar exploração espacial` deve retornar links da Wikipédia.
  - `clima` deve retornar a previsão da Open-Meteo para a cidade cadastrada.
  - `ler página https://docs.python.org/3/` deve retornar um trecho e a fonte.
- [ ] **Saída.** Toque em **Sair** no painel e verifique se ele volta à tela
  de login.

A migração da memória é opcional. Para conferi-la, pare o painel, saia do
Orion no terminal e rode `python3 main.py --migrar-memoria`. O comando
preserva o JSON original. Reabra o painel e confirme que seus dados aparecem.

Se algo falhar, anote **o item, o que você fez e a mensagem exibida**. Se
mandar uma captura, deixe a senha fora da imagem.
