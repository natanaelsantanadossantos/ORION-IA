# ORION IA

Inteligência a serviço das pessoas. Assistente pessoal em Python, versão **0.6.1 — Bellatrix**.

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
e título e data quando disponíveis. Pesquisas por palavras-chave ficam para
uma etapa futura. A suíte simula a rede.
