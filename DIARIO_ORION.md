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
