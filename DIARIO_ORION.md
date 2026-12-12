# Diário do ORION

## 03/12/2026 — v0.6.1 Bellatrix

- Auditoria da `main` no commit `2b2af37`. O histórico confirma Genesis, Core e
  Bellatrix. O cabeçalho do programa já anunciava 0.6 enquanto o README ainda
  registrava Genesis. O código usa a biblioteca padrão do Python e inclui
  terminal, identidade, data e hora, memória do nome, filtro de comandos e um
  portal de internet que informa que a pesquisa está desativada.
- Baseline no Python 3.12.14, com `python3 main.py` e comandos de ajuda, hora,
  internet e saída. A descoberta de testes encontrou zero testes na versão 0.6.
- A memória agora permite guardar, consultar, corrigir e esquecer nome, cidade
  e trabalho. A gravação substitui o JSON de forma atômica e preserva arquivos
  inválidos para recuperação. A seleção de comandos de memória aceita espaços,
  caixa e acentos, preservando a grafia dos valores.
- O arquivo local de memória saiu do índice Git. Clones existentes devem preservar
  uma cópia local antes de atualizar para esta versão se houver dados a manter.
  Commits antigos continuam contendo o arquivo histórico.
- Verificação com `python3 -m unittest discover -s tests -v`. Os testes usam
  memória temporária e exercitam fluxo no terminal, migração, persistência,
  edição, exclusão, arquivo inválido e falha de gravação.
- Próxima etapa após revisão: capacidade e política no núcleo de segurança,
  seguida do Portal Seguro com rede simulada e estados reais dos módulos.

## 03/12/2026 — Núcleo de Segurança da fase 0.6.x

- A memória verifica a política central no ponto de leitura e gravação. O
  Portal Seguro pode consultar seu estado. A política nega operações de rede,
  módulos desconhecidos e capacidades sem permissão explícita.
- O filtro legado reconhece comandos bloqueados com variações de caixa,
  acentos e espaços. Os logs de diagnóstico registram decisões sem o texto
  digitado. O arquivo de memória recusa links simbólicos.
- Esta política cobre as operações expostas pelo aplicativo. O filtro de
  frases complementa a política; as permissões do sistema continuam sendo
  responsabilidade do ambiente de execução.
- Verificação com `python3 -m unittest discover -s tests -v`, incluindo
  permissões negadas, integridade da memória e ausência de entradas nos logs.
- Próxima etapa: adicionar consulta de leitura com rede simulada em testes e
  representar os estados operacionais no terminal.

### Decisão do proprietário — administrador único

- O ORION terá um único administrador, o proprietário. Somente a identidade
  autenticada do proprietário poderá acessar funções administrativas ou alterar
  permissões.
- A autenticação administrativa ainda precisa ser implementada. Antes de
  disponibilizar funções administrativas, testar o acesso do proprietário e a
  recusa de sessões sem autenticação ou autenticadas como outra pessoa.

## 03/12/2026 — Cadastro administrativo no terminal

- Cadastro inicial exclusivo no terminal privado. A senha é lida sem eco e
  a credencial usa scrypt com sal aleatório. Um novo cadastro não substitui
  a credencial existente.
- O painel de estado exige autenticação no processo atual. O logout e a
  saída do processo encerram a sessão. O cadastro é local à instância.
- Próxima etapa: aplicar a verificação às futuras operações administrativas
  quando elas forem introduzidas e retomar o Portal Seguro.

## 03/12/2026 — Portal Seguro de leitura

- Consulta HTTPS por URL de documentação Python, com opt-in da instância e
  sessão administrativa. A URL e o destino de DNS são verificados a cada
  redirecionamento. O resultado inclui um trecho textual e atribuição.
- As verificações cobrem modos desativado e sem login, redirecionamentos,
  endereço privado, tamanho, formato e timeout com dependências simuladas.
  A conexão HTTPS com uma fonte real ainda precisa ser verificada.
- Próxima etapa: expor os estados operacionais dos módulos na Constelação.

## 03/12/2026 — Constelação no terminal

- O comando `constelação` mostra os módulos com estados em texto e destaca o
  Núcleo de Segurança. O Portal Seguro reflete o opt-in e a sessão de
  administrador. A tela consulta apenas o estado local.
- Teste do fluxo de terminal cobre portal desativado, bloqueado e disponível,
  além da sessão administrativa. Próxima fase do plano: ferramentas pessoais
  e pesquisa da v0.7 em entregas incrementais.

## 03/12/2026 — Primeira entrega da v0.7: tarefas pessoais

- Criação, listagem, edição, conclusão e exclusão de tarefas no terminal.
- Tarefas usam um arquivo SQLite local para manter IDs estáveis e gravações
  transacionais. A memória anterior continua em JSON.
- Próximas entregas poderão incluir campos opcionais e agenda. Lembretes em
  segundo plano dependem de um serviço de entrega.

## 03/12/2026 — v0.7: prazos e prioridades

- Prazos e prioridades opcionais podem ser definidos, alterados e removidos.
- O SQLite adiciona os campos na primeira gravação, dentro de uma transação.
  A listagem de um banco antigo continua funcionando antes da migração.
- Testes cobrem migração, datas inválidas e persistência dos campos.
- Decisão do proprietário: continuar na branch local e publicar na v1.0.

## 03/12/2026 — v0.7: agenda local

- Compromissos persistem localmente e podem ser criados e cancelados mediante
  confirmação. Listagem em ordem de horário e fuso IANA configurável.
- Agenda e tarefas compartilham o controle transacional, com arquivos locais
  separados e permissões por módulo. Horários inválidos ou ambíguos são recusados.
- Próxima etapa: definir o fluxo de lembretes e a entrega de notificações.

## 03/12/2026 — v0.7: lembretes da agenda

- O usuário confirma a antecedência do aviso. A agenda guarda a data de aviso
  em UTC e o Orion mostra os avisos pendentes ao iniciar ou por comando.
- O usuário marca um aviso como visto. Avisos de compromissos passados
  continuam pendentes até serem vistos ou até o compromisso ser cancelado.
- A migração adiciona o campo de lembrete na primeira gravação sem trocar os
  números dos compromissos. Entrega em segundo plano continua pendente.

## 03/12/2026 — v0.7: clima

- Previsão diária via Open-Meteo, usando a cidade da memória e escolha de local
  quando houver resultados múltiplos.
- A consulta requer opt-in e sessão administrativa. Geocodificação e previsão
  usam os seus próprios domínios autorizados dentro do Portal Seguro.
- Testes simulam previsão, recusa, cidade ausente, locais múltiplos e falha de
  rede. A API real ainda precisa ser verificada no ambiente alvo.

## 03/12/2026 — v0.7: pesquisa por tema

- Pesquisa enciclopédica por palavras-chave na Wikipédia em português, com
  até três trechos atribuídos à fonte. Consulta condicionada ao opt-in e à
  sessão administrativa.
- Clima e pesquisa reutilizam a leitura JSON do Portal Seguro. Os testes
  simulam tráfego e cobrem retorno, bloqueio, ausência de resultados e falha.
  Falta validar a API real no ambiente alvo.

## 03/12/2026 — Revisão da v0.7 antes da interface móvel

- Python 3.12: 35 testes passaram com `python3 -m unittest discover -s tests -q`.
- Teste integrado em diretório temporário, com três processos do terminal:
  nome persistido, tarefa com prioridade, compromisso e aviso persistidos,
  aviso marcado como visto e Constelação exibida.
- A conexão HTTPS direta do Portal Seguro retornou `ConnectionRefusedError`
  para a documentação Python, Wikipédia e geocodificação da Open-Meteo neste
  ambiente Cloud. As consultas simuladas passaram. A validação com rede
  real no ambiente de uso permanece pendente.
- Próxima etapa proposta: uma interface móvel privada que compartilhe o
  núcleo do terminal e exija autenticação antes de exibir dados pessoais.

## 03/12/2026 — Primeira interface móvel privada

- Painel responsivo de consulta para memória, tarefas e agenda usando os
  dados do terminal. O login usa a credencial de administrador da instância.
- Sessão temporária, saída explícita, limitação de tentativas e cookies
  restritos. O servidor de desenvolvimento escuta apenas no loopback.
- Próxima etapa: adicionar ações de edição autenticadas à interface.

## 03/12/2026 — Publicação da prévia v0.7

- Por solicitação do proprietário, publicar o progresso atual na branch de
  revisão existente, como versão de desenvolvimento da v0.7.
- A publicação inclui Constelação, tarefas, agenda, lembretes de terminal,
  clima, pesquisa e painel móvel privado para consulta.
- Validação com 36 testes. A v1.0 continua reservada ao lançamento final.

## 03/12/2026 — Edição pelo painel privado

- Formulários móveis para salvar e remover campos da memória, criar, editar,
  concluir e excluir tarefas, e criar ou cancelar compromissos.
- Gravação exige sessão e token de formulário. Remoções e alterações de
  agenda pedem confirmação. Os dados são os mesmos do terminal.
- Testes usam dados isolados e verificam sessão, token, confirmação e
  persistência. Lembretes, prazos e prioridades seguem no terminal.

## 03/12/2026 — Candidata 1.0.0-rc.1

- Painel móvel administra memória, tarefas, prazos, prioridades, compromissos
  e lembretes com a mesma persistência do terminal.
- Consultas de texto e voz opcional. O ditado usa reconhecimento local pt-BR
  com ativação manual, campo revisável e interrupção. A leitura requer uma
  voz em português no dispositivo.
- Migração SQLite explícita e idempotente da memória, com validação e
  preservação do JSON. Gravações por campo são transacionais após a migração.
- Testes de regressão em Python e verificações do fluxo de voz simulado em
  Node. Aceite pendente no Android para áudio e rede externa.
- Finanças, arquivos e integrações da proposta 0.8–0.9 continuam em aberto.
  A candidata será revisada antes de marcar e publicar a versão final.

## 03/12/2026 — Recuperação do acesso do proprietário

- Novo comando de redefinição no terminal privado. A credencial é trocada de
  forma atômica e a senha anterior perde a validade.
- Sessões do painel e do terminal detectam a troca da credencial. Nenhum
  registro de memória, tarefa ou agenda é alterado.

## 03/12/2026 — Compatibilidade de voz no Android

- O painel oferece o serviço de voz do navegador quando o reconhecimento
  local ou a voz local em português não estão disponíveis. Cada uso que
  pode recorrer a um serviço externo exige confirmação na interface.
- O fluxo de voz continua acionado manualmente. O comando ditado só é
  enviado ao servidor após revisão e toque em Consultar.
- Testes de voz simulados cobrem a alternativa no navegador e a recusa
  de consentimento. O teste no aparelho permanece pendente.

## 04/12/2026 — Diagnóstico de rede para o aceite da v1.0

- O proprietário confirmou ditado e leitura em voz alta no Android.
- O Portal Seguro, a pesquisa e o clima passaram a indicar recusa de conexão,
  erro de DNS, tempo limite e falha de certificado sem mostrar exceções brutas.
- O ambiente Codex Cloud voltou a recusar a conexão HTTPS direta às três
  fontes. A validação real segue pendente no Codespace.

## 04/12/2026 — Validação da candidata à v1.0

- O proprietário confirmou o acesso ao painel privado pelo Android, o ditado
  e a leitura em voz alta.
- No Codespace, a pesquisa da Wikipédia retornou artigos com links, a
  Open-Meteo retornou a previsão e o Portal Seguro abriu a documentação do
  Python com título, endereço e trecho. A página não informou data de
  publicação no metadado lido pelo Orion.
- Na regressão local, passaram 43 testes Python e a suíte de voz em Node.
  A migração SQLite foi verificada com dados fictícios.
- A candidata segue em revisão no pull request #1. Lembretes ainda dependem
  da consulta no Orion e as propostas de finanças, arquivos e integrações
  continuam fora desta versão.

## 05/12/2026 — Orion IA v1.0.0

- A primeira versão estável consolida terminal e painel privado, memória,
  tarefas, agenda, lembretes consultáveis, voz opcional e Portal Seguro.
- Verificação automatizada com 43 testes Python e a suíte de voz em Node.
  O proprietário validou voz no Android e consultas reais no Codespace.
- A lista de conferência do lançamento está em [CONFERENCIA_V1.md](CONFERENCIA_V1.md).
- A versão 2.0 terá planejamento e validação próprios.

## 05/12/2026 — Início do ciclo pós-v1.0

- As consultas de nome, tarefas, agenda e hora compartilham o mesmo tratamento
  no painel e no terminal. As listas incluem IDs, estados e detalhes salvos.
- A consulta de hora usa o fuso da agenda. O painel mantém as alterações
  nos formulários próprios, com acesso e confirmações já existentes.
- A primeira entrega prepara a integração futura de um modelo opcional.

## 05/12/2026 — Protótipo de interpretação com modelo local

- `perguntar` dá acesso opcional a um classificador Ollama na própria
  instância, com configuração explícita e sessão administrativa.
- O resultado só pode selecionar quatro consultas já existentes. Testes
  simulam o modelo, o timeout e resultados fora das categorias previstas.
- A validação com um modelo instalado no ambiente de uso está pendente.

## 05/12/2026 — Constelação no painel móvel

- A Constelação do painel privado ganhou um fundo provisório de estrelas,
  com o Núcleo de Segurança em destaque e atalhos para Memória, Tarefas e
  Agenda. O Portal Seguro mostra seu estado no ambiente e indica o terminal
  como local de uso.
- A navegação usa rótulos e links acessíveis. A composição visual ainda precisa
  ser conferida no Android antes de fixar a identidade definitiva.

## 11/12/2026 — Prévia integrada

- Reúne as entregas de Constelação, consultas compartilhadas e interpretação
  opcional com Ollama em uma branch para teste no mesmo Codespace.
- O README descreve a inicialização e os testes pelo celular. A suíte
  automatizada usa um serviço simulado para validar o classificador.
