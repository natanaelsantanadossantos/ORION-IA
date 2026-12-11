# ORION IA

Inteligência a serviço das pessoas. Assistente pessoal em Python, **v1.0.0**.

## Executar

Com Python 3.12 (versão verificada), abra a pasta do projeto e rode `python3 main.py`.
Pelo Android, abra um terminal no ambiente de desenvolvimento em nuvem, como o
Codespaces pelo navegador, e use o mesmo comando. O modo texto usa a biblioteca
padrão do Python.

## Memória local

- `meu nome é Pessoa Teste` ou `lembrar cidade São Paulo` solicita o armazenamento.
- `corrigir trabalho Designer` atualiza o valor.
- `consultar memória` lista os dados. `minha cidade`, `meu trabalho` e
  `qual é meu nome` consultam um campo.
- `esquecer cidade` remove o campo.

Use apenas os campos nome, cidade e trabalho. O arquivo local `memoria.json`
é ignorado pelo Git. A versão antiga do arquivo é migrada na primeira gravação.
Se o Orion informar que o arquivo está inválido, guarde uma cópia e corrija-o
antes de tentar escrever novamente.

Para testar, rode `python3 -m unittest discover -s tests -v`.

Veja o [Diário do ORION](DIARIO_ORION.md) para a auditoria e o andamento.

## Administrador único

No terminal privado da sua própria instância, execute
`python3 main.py --cadastrar-admin`. Defina e confirme uma senha de pelo menos
15 caracteres no próprio terminal. Pelo celular, use o terminal do Codespaces
ou do seu ambiente privado no navegador.

Depois, execute `python3 main.py`. Use `entrar admin` para autenticar,
`painel admin` para verificar a sessão e `sair admin` para encerrá-la. Sair do
ORION também encerra a sessão. O cadastro usa uma credencial derivada da senha
no arquivo local ignorado `administrador.local.json`. Cada instância privada
tem seu próprio cadastro. A etapa atual cobre o terminal privado, onde o
proprietário controla a conta do sistema e o acesso aos arquivos.

## Portal Seguro de Internet

A leitura fica desativada por padrão. Para habilitá-la na sua instância privada,
inicie com `ORION_PORTAL_LEITURA=1 python3 main.py`, use `entrar admin` e
digite `ler página https://docs.python.org/pt-br/3/`. A consulta aceita URLs
HTTPS de `docs.python.org`. O resultado inclui um trecho da página, a fonte
e título e data quando disponíveis. A pesquisa por tema é descrita abaixo. A suíte simula a rede.

## Constelação

Digite `constelação` no terminal ou abra os cartões da Constelação no painel
privado. Cada estrela mostra sua função, estado e controle de acesso. O Núcleo
de Segurança fica em destaque. O estado do Portal Seguro reflete a configuração
de leitura e a sessão. O estado **Configurado** do modelo local indica que há
um nome de modelo válido no ambiente. A disponibilidade do Ollama é conferida
na hora da consulta.

## Tarefas pessoais

No prompt do Orion, use:

- `tarefa criar Revisar roteiro`
- `tarefas` para listar pendentes e concluídas com seus números.
- `tarefa editar 1 Revisar roteiro do episódio`
- `tarefa concluir 1`
- `tarefa excluir 1`

Use o número que o Orion mostrar na lista. As tarefas ficam no arquivo
`tarefas.local.sqlite3`, ignorado pelo Git e vinculado ao ambiente em que
foram criadas. Esta etapa adiciona o controle básico de tarefas.

Para acrescentar detalhes a uma tarefa, use `tarefa prazo 1 2026-12-10`
(data no formato AAAA-MM-DD) e `tarefa prioridade 1 alta` (baixa, média ou
alta). Use `tarefa prazo 1 limpar` ou `tarefa prioridade 1 limpar` para
remover cada campo. O comando `tarefas` exibe os campos preenchidos.

## Agenda local

- `agenda criar 2026-12-10 19:30 Gravar podcast` prepara um compromisso.
- `agenda` lista os compromissos por horário.
- `agenda cancelar 1` pede confirmação para retirar o compromisso da lista.

Responda `sim` para confirmar uma alteração. O padrão é `America/Sao_Paulo`.
Para mudar o fuso de entrada e exibição, defina `ORION_FUSO_HORARIO` com um
identificador IANA antes de iniciar o Orion. A agenda guarda os horários em UTC
em `agenda.local.sqlite3`, ignorado pelo Git. A entrega atual é a agenda local.
Notificações e calendários externos são etapas futuras.

Para preparar um aviso, use `agenda lembrete 1 30` e confirme. O aviso passa
a aparecer 30 minutos antes do compromisso, ao abrir o Orion ou ao usar
`agenda lembretes`. Use `agenda visto 1` para reconhecer um aviso pendente.
Agendar de novo substitui a antecedência anterior. Um compromisso cancelado
perde seu lembrete. Os avisos ficam disponíveis no terminal, sem entrega em
segundo plano ou notificações no celular.

## Clima

Cadastre a cidade com `lembrar cidade São Paulo`. Com o Portal Seguro
habilitado e uma sessão administrativa ativa, digite `clima`. A consulta
envia o nome da cidade à Open-Meteo para localizar o município e usa as
coordenadas retornadas para buscar a previsão diária. Se houver mais de um
local, escolha um na lista. O resultado mostra data, temperaturas, chance
de chuva e fonte.

## Pesquisa por tema

Use `pesquisar <tema>` com o Portal Seguro habilitado e uma sessão
administrativa ativa. O Orion envia o tema à Wikipédia em português e
mostra até três resultados enciclopédicos, com trechos e links dos artigos.

## Painel móvel privado

Execute `python3 orion_web.py` para abrir o painel local na porta 3000.
O servidor escuta no loopback. Para acesso remoto, use o encaminhamento
privado do ambiente, com endereço HTTPS e acesso restrito à sua conta.
Entre com a senha definida por `python3 main.py --cadastrar-admin` na
mesma instância. O painel permite editar a memória, gerenciar tarefas e seus
prazos e prioridades, e criar ou cancelar compromissos e lembretes.

### Testar pelo Codespaces no celular

Abra a branch de revisão no seu Codespace ou atualize o Codespace existente
com `git pull --ff-only`. No terminal do Codespace, rode `python3 orion_web.py`.
Abra a aba **Portas**, escolha **3000** e mantenha a visibilidade **Privada**.
Abra o endereço encaminhado no navegador e entre com a senha de administrador
cadastrada nesse Codespace.

O painel e o terminal compartilham os arquivos locais. A suíte automatizada
usa rede simulada. As consultas reais foram verificadas no Codespace durante
a revisão da candidata.


## Consultas por texto e voz

No painel autenticado, digite um comando como `minhas tarefas`,
`qual é meu nome`, `agenda` ou `hora`. **Ditar comando** só inicia
um reconhecimento local em navegadores compatíveis com o pacote pt-BR.
Confira a transcrição e toque em **Consultar**. **Ouvir resposta** usa
uma voz local em português quando disponível. Se o dispositivo não oferecer
voz local, o Orion oferece o serviço de voz do navegador após confirmação
explícita. Esse serviço pode processar o áudio do ditado ou o texto da
resposta fora do dispositivo. O servidor do Orion recebe apenas o comando
que você confirmar no formulário. A gravação e a leitura podem ser
interrompidas, e os comandos também funcionam por texto.

## Migrar a memória para SQLite

Pare o painel e feche as sessões do terminal do Orion antes de migrar.
Da mesma pasta que contém os dados, rode `python3 main.py --migrar-memoria`.
A migração valida `memoria.json`, preserva o original e publica um arquivo
`memoria.local.sqlite3` depois que a cópia estiver completa. Ao encontrar
o banco, o terminal e o painel passam a usá-lo. Executar o comando mais de
uma vez preserva as alterações já gravadas no SQLite.

## Conferência da v1.0

Use a [lista de conferência pelo celular](CONFERENCIA_V1.md) para validar
a versão no seu Codespace. A suíte local usa `python3 -m unittest discover -s tests -q`
e `node --test tests/test_voz.cjs`. Lembretes ficam disponíveis no Orion.
Notificações em segundo plano, finanças, arquivos e integrações são etapas futuras.

### Redefinir a senha de administrador

Se esqueceu a senha, use o terminal privado da mesma instância e rode
`python3 main.py --redefinir-admin`. Crie e confirme uma nova senha de pelo
menos 15 caracteres. O Orion substitui a credencial local após validar a
entrada e encerra as sessões anteriores. Memória, tarefas e agenda são
preservadas. Em um ambiente sem cadastro, use `--cadastrar-admin`.

## Modelo local opcional

O Orion continua aceitando comandos diretos como `tarefas` e `hora`.
Para testar perguntas em linguagem natural, execute um Ollama local com
um modelo já baixado na mesma instância do Orion. O serviço deve escutar
somente em `127.0.0.1:11434`. Para manter o processamento no ambiente,
inicie o Ollama com `OLLAMA_NO_CLOUD=1`, sem instalar modelos de nuvem.

Defina `ORION_MODELO_LOCAL` com o nome exato do modelo ao iniciar o Orion.
Por exemplo, com `qwen2.5:0.5b` já baixado:

```bash
ORION_MODELO_LOCAL=qwen2.5:0.5b python3 main.py
```

Use `entrar admin` e experimente `perguntar Como estou registrado?`.
O painel aceita a mesma pergunta se for iniciado com a variável definida.
O Ollama recebe o texto digitado após `perguntar`. O Orion interpreta a
categoria retornada e consulta seus dados diretamente, sem passá-los ao
modelo. Se o serviço falhar, use `meu nome`, `tarefas`, `agenda` ou `hora`.

## Testar a versão integrada no Codespace

Use o mesmo Codespace em que cadastrou o administrador. Pare o painel
antigo com **Ctrl+C** no terminal em que ele roda. Com os arquivos de código
salvos, execute um comando por vez:

```bash
git fetch origin
git switch --detach origin/orion/integracao
python3 orion_web.py
```

Abra **Portas → 3000 → Abrir no navegador** com visibilidade **Privada** e
entre com sua senha. Esta branch reúne a Constelação, as consultas do painel
e do terminal e o classificador local opcional.

- Abra os cartões **Memória**, **Tarefas** e **Agenda** na Constelação.
  Confira o controle de acesso e toque em **Abrir** seguido do nome da estrela
  para verificar o destino.
- Toque em **Sair** e recarregue o painel. Confira se ele volta à tela de
  autenticação. No terminal, rode `constelação` antes e depois de
  `entrar admin` com `ORION_PORTAL_LEITURA=1` e confira a transição de
  **Bloqueado** para **Disponível** no Portal.
- Nas operações de remoção da memória, exclusão de tarefas e cancelamento
  de compromissos, confira a confirmação usando dados fictícios.
- Compare `qual é meu nome`, `tarefas`, `agenda` e `hora` no painel e no
  terminal. Use outro terminal para executar `python3 main.py`.
- Se já tiver o Ollama local rodando e o modelo baixado, inicie o Orion com
  `ORION_MODELO_LOCAL=qwen2.5:0.5b python3 main.py`. Entre como administrador
  e teste `perguntar Como estou registrado?`. Para testar no painel, inicie
  `orion_web.py` com a mesma variável.
- Use a [lista de conferência](CONFERENCIA_V1.md) para voz, agenda, tarefas
  e rede. Para testar esta branch, use o comando de troca de versão acima.

O terminal e o painel padrão usam a biblioteca padrão do Python. O Ollama
é necessário apenas para `perguntar`. Os testes automatizados podem ser
rodados com `python3 -m unittest discover -s tests -q` e
`node --test tests/test_voz.cjs`.
