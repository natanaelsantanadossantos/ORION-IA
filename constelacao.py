"""Catálogo compartilhado das capacidades e dos controles da Constelação."""

from dataclasses import dataclass

from modelo_local import modelo_configurado


@dataclass(frozen=True)
class Estrela:
    nome: str
    estado: str
    funcao: str
    acesso: str
    destino: str = ""


def estrelas(estado_portal, admin_autenticado):
    estado_admin = "Sessão ativa" if admin_autenticado else "Bloqueado até o login"
    estado_modelo = "Desativado"
    if modelo_configurado():
        estado_modelo = "Configurado" if admin_autenticado else "Bloqueado até o login"

    return (
        Estrela("Núcleo de Segurança", "Ativo, estrela principal",
                "Aplica as regras de autorização das ferramentas.",
                "O painel exige sessão administrativa. Formulários validam a sessão e o token CSRF."),
        Estrela("Administração", estado_admin,
                "Autoriza o acesso ao painel e às funções administrativas.",
                "A credencial pertence à instância. Sair encerra a sessão."),
        Estrela("Memória", "Disponível", "Consulta e organiza nome, cidade e trabalho.",
                "No painel, editar exige sessão e remover exige confirmação.", "memoria"),
        Estrela("Tarefas", "Disponível", "Organiza tarefas, prazos e prioridades.",
                "No painel, alterações exigem sessão e exclusão exige confirmação.", "tarefas"),
        Estrela("Agenda", "Disponível", "Organiza compromissos e lembretes no fuso local.",
                "No painel, criar, cancelar e definir lembretes exigem confirmação.", "agenda"),
        Estrela("Comunicação", "Disponível", "Recebe consultas por texto e oferece voz no painel.",
                "O ditado depende de ativação manual, permissão e suporte do navegador.", "conversa"),
        Estrela("Tempo", "Disponível", "Informa a hora no fuso da agenda.",
                "A consulta usa o relógio da instância.", "conversa"),
        Estrela("Identidade", "Disponível no terminal", "Informa o nome e o objetivo do Orion.",
                "Respostas definidas pelo próprio sistema."),
        Estrela("Sistema", "Disponível no terminal", "Mostra ajuda e encerra o programa.",
                "Usa comandos definidos pelo Orion."),
        Estrela("Portal Seguro de Internet", estado_portal, "Lê páginas autorizadas.",
                "Exige ativação e sessão administrativa. Usa HTTPS e aplica limites de leitura."),
        Estrela("Pesquisa", estado_portal, "Busca artigos na Wikipédia em português.",
                "Exige ativação do Portal e sessão administrativa."),
        Estrela("Clima", estado_portal, "Consulta previsões do Open-Meteo.",
                "Exige ativação do Portal e sessão administrativa."),
        Estrela("Modelo local", estado_modelo, "Interpreta perguntas sobre nome, tarefas, agenda e hora.",
                "Exige sessão administrativa e Ollama local. A classificação só seleciona consultas.",
                "conversa"),
        Estrela("Aprendizado", "Indisponível", "Capacidade reservada para evolução futura.",
                "Sem operações habilitadas."),
        Estrela("Finanças", "Em planejamento", "Registros e orçamento pessoal.",
                "Sem operações habilitadas."),
        Estrela("Arquivos", "Em planejamento", "Organização de arquivos autorizados.",
                "Sem operações habilitadas."),
    )
