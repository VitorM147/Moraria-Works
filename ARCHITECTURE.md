# Arquitetura
## Decisão de implantação
| Critério | A · Local, selecionada | B · VM gratuita | C · Híbrida, contingência |
|---|---|---|---|
| Execução | Python nativo ou WSL2; fila e painel locais | VM Always Free elegível, sujeita a disponibilidade | Entrada de eventos externa, processamento local quando disponível |
| Recursos | CPU/RAM do PC; ajustar modelo ao hardware | Forma e região elegíveis; inferência pode exceder RAM | CPU limitada no receptor; trabalho pesado no PC |
| Persistência | SQLite transacional e cópia externa periódica | Volume persistente e backup fora da VM | Fila remota e confirmação após gravação local |
| Disponibilidade | Dorme com o PC | Pode funcionar com PC desligado; capacidade ociosa pode ser retomada pela Oracle | Recepção pode continuar; entrega aguarda worker |
| Segurança | Loopback e usuário individual | Exige atualização, firewall, SSH e administração de credenciais | Autenticar eventos, deduplicar IDs e restringir campos |
| Custo | Sem nova assinatura; energia incremental variável | Conferir gratuidade do conjunto de disco, IP e tráfego | Exigir plano com corte de uso; respeitar retenção |
| Manutenção e escala | Um escritor; replicar somente após medir fila | Mais manutenção; escala limitada à cota | Maior complexidade de reprocessamento e reconciliação |
| Recuperação | Reabrir SQLite e retomar etapa pendente | Restaurar snapshot em VM ou PC | Reentregar evento com ID idempotente |

B e C são opções de implantação futuras. A já roda no pacote. Para 24/7 imediato, usar máquina pessoal existente ligada, alimentação confiável e início automático por usuário. Para 24/7 com o PC desligado, seria necessário outro host elegível permanentemente ativo. Não há garantia universal gratuita de capacidade, disponibilidade ou cota de IA. Uma página estática distribui materiais aprovados. Um runner executa jobs finitos.

## Caminho dos dados
O briefing abre um projeto e enfileira Atlas. Cada etapa lê os materiais da mesma versão, grava suas entregas, registra o evento e libera a próxima etapa dentro de uma única transação SQLite. BEGIN IMMEDIATE serializa os escritores. Se o processo morrer antes do commit, a etapa continua pendente. Uma falha de dados vira estado de falha e requer retry. Cada projeto abre no máximo três etapas determinísticas por revisão. A fila de pareceres tem reserva separada por provedor.

O painel calcula SHA-256 do conjunto ordenado de artefatos. A decisão exige o hash corrente sob bloqueio e uma justificativa. Uma revisão cria novos materiais e conserva os anteriores. O painel exibe a versão corrente. O histórico e os artefatos anteriores ficam no backup. Conteúdo de fontes e respostas nunca é executado pelo orquestrador. O produto Python empacotado vem do código local versionado.

## Evolução
Começar com um proprietário e um banco por empresa. Para isolamento de clientes, usar bancos, diretórios e usuários de sistema independentes. Migrar para filas distribuídas e PostgreSQL se contenção entre escritores se tornar um gargalo medido. Paperclip é candidato nesse estágio. Habblaud depende de testar a compatibilidade dos eventos e dos hooks antes de conectar.
