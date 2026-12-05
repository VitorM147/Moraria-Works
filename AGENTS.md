# Operação dos agentes
Presidente: proprietário humano. Duas equipes iniciais: Inteligência e validação (Atlas e Íris), Produto e entrega (Forge). Íris responde diretamente ao presidente nas revisões. Cada agente tem prompt individual, superior, missão, indicador, permissões e critério de aceite em agents/organization.json e agents/*.md. O catálogo lista dez funções. Somente três participam do fluxo automático padrão. Os nomes das funções não representam dez sessões de IA em execução.

A primeira especialidade é a conciliação CSV; a segunda é a avaliação da evidência e da oferta. Cada execução consulta somente o briefing e os materiais do projeto e revisão relevantes. Os executores padrão calculam e geram arquivos com código local. O adaptador opcional chama o modelo local para análise de Atlas e revisão de Íris. Forge pode receber tarefas através do cliente Codex operado pelo proprietário.

A reserva cobre COO, CTO, CFO, estratégia/pesquisa, DevOps, comercial e marketing. Abrir atendimento, P&D ou novo squad quando houver gargalo documentado, demanda acumulada, objetivo, limite e indicador. O responsável entrega plano reversível e solicita decisão humana para ampliar escopo.

Verde: trabalho interno. Amarelo: revisão de escopo, evidência, plugin ou canal. Vermelho: ação externa ou financeira. Um agente não aumenta suas próprias permissões. Um fornecedor de modelo tampouco recebe permissão de shell, publicação ou venda pelo pacote.
