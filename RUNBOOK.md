# Operação local
## Instalação e inspeção
No Windows, execute py -3 --version. Se necessário instale Python 3.10+ pelo instalador oficial do Python. Os scripts scripts/install.ps1 e scripts/install.sh verificam Python e preparam SQLite. O fluxo principal não precisa de pip, Docker ou WSL. Se usar WSL2, prefira guardar o banco no sistema de arquivos Linux. Inspecione Linux com bash scripts/inspect.sh. No Windows, use Get-ComputerInfo e Get-Volume. O hardware visto no teste foi o do ambiente de execução.

## Primeiro ciclo
Comandos abaixo em formato Linux. No PowerShell substitua python3 por py -3. Execute dentro da pasta do README.

```bash
python3 operate.py init
python3 operate.py new examples/experimento.json
python3 operate.py run
python3 operate.py list
python3 operate.py office
```

Abra http://127.0.0.1:8765. Use Ctrl+C para encerrar. A fila e o painel podem rodar em dois terminais. Para consumir novos eventos enquanto a máquina estiver ligada, execute python3 worker.py. No Windows, para iniciar no login, configure uma tarefa do Agendador para o Python do usuário com argumento worker.py e diretório inicial igual à pasta do projeto. O agendamento no seu computador depende de configuração local. O worker checa a fila a cada três segundos e não chama modelos quando ocioso.

O comando new imprime o ID. Os exemplos usam 1 para a primeira base. O parâmetro global --db deve vir antes do subcomando. Cada empresa pode usar um banco próprio. company.py continua acessível para as tarefas simples da v0.1; os experimentos ficam em tabelas separadas.

## Entrega e aprovação
```bash
python3 operate.py export 1 exports-piloto-1
python3 product/reconcile.py examples/vendas.csv examples/extrato.csv
python3 -m unittest discover -s tests -v
```

A pasta de exportação deve ser nova. Para dados reais, use CSV UTF-8 com cabeçalho id,valor e ponto decimal, sem separador de milhar, uma referência única por arquivo. Ausência de correspondência gera uma linha no JSON. Colunas, duplicatas e valores incompatíveis exigem correção. A aplicação nunca se conecta ao banco ou à conta bancária do cliente.

Confira materiais, selecione aprovar, revisar, rejeitar ou suspender e descreva a razão. Para nova versão após aprovar ou solicitar revisão, edite uma cópia do briefing e execute operate.py revise 1 seu-brief.json e operate.py run. A decisão anterior fica no log. Após aprovação externa específica, distribuição e comunicação são manuais.

## Operação com IA
Execute as assinaturas na interface oficial da conta pessoal. Consulte as cotas antes de enviar. Na fila abaixo, next exibe o briefing reservado; copie para o cliente autorizado e salve a resposta em UTF-8. Após interrupção, next recupera a reserva existente. Associe cota ao horário de renovação mostrado pelo provedor, incluindo o fuso. Substitua a data ilustrativa por um horário futuro real.

```bash
python3 providers.py add 1 grok "Classifique os sinais de intenção de compra e identifique a fonte de cada um."
python3 providers.py next grok
python3 providers.py finish 1 resposta.txt
python3 providers.py list
python3 providers.py pause grok 2027-01-01T10:00:00-03:00
```

Provedores válidos: grok, claude e codex. Cada um tem uma reserva ativa corrente. Depois da pausa, next libera a reserva ao atingir o horário. Os resultados entram como materiais da revisão e invalidam um formulário antigo. A aplicação não lê saldo das assinaturas. Um operador pode direcionar uma nova tarefa para outro provedor autorizado. Nenhum fallback pago está configurado.

Para inferência automática em máquina pessoal, instale Ollama, configure o servidor em modo local com OLLAMA_NO_CLOUD=1, reinicie-o e escolha um modelo já instalado e licenciado para sua finalidade. Execute antes de aprovar:

```bash
ollama list
python3 inference.py 1 NOME_LOCAL_EXATO
```

Esse comando solicita uma análise de Atlas e entrega o parecer a Íris para revisão. Duas gerações de até 512 tokens, timeout de socket de 120 s e uma dupla por revisão concluída. Metadados de consumo retornados pelo modelo entram no histórico. Uma falha descarta a dupla incompleta e registra erro; após corrigir o servidor, repita o comando. O bloqueio de escrita durante a inferência reduz a capacidade de outros escritores. Não habilite este modo em máquina compartilhada. O núcleo funciona sem modelo.

## Radar e seleção
```bash
python3 radar.py --geo BR
python3 radar.py --list
python3 operate.py radar 1 tendencias.csv
python3 evaluate.py 1 notas-preenchidas.json
```

O RSS público tem endpoint fixo e coleta pontual. Alternativa: exportar CSV do Google Trends e anexar a amostra ao histórico. Um sinal de busca exige evidência separada de comprador. Preencha uma cópia de examples/notas.json com as doze notas de 0 a 10; maior é melhor, inclusive nos critérios de baixo custo, risco e competição. A média simples é uma regra inicial, ajustável mediante evidência. Para acompanhar diariamente, agende uma execução do coletor no próprio Windows quando o computador estiver disponível.

## Plugins e onboarding
```bash
python3 plugins.py install plugins/service-brief.json
python3 plugins.py list
python3 operate.py new examples/servico.json
python3 operate.py run
python3 operate.py observe 2 "Registrar evidência de uma competência ausente e responsável proposto"
python3 plugins.py disable service-brief
```

Substitua os dados ilustrativos de servico.json antes de uso comercial. Um template com o mesmo ID exige nova versão para mudar conteúdo. Reinstalar uma versão preservada faz rollback para novos projetos. Cada projeto guarda seu próprio snapshot.

## Caixa, recuperação e backup
```bash
python3 finance.py mes 2026-12
python3 operate.py backup copia-empresa.sqlite
python3 operate.py --db recuperada.sqlite restore copia-empresa.sqlite
python3 operate.py --db recuperada.sqlite list
```

Após pagamento comprovado, use finance.py registrar ID DATA TIPO CENTAVOS REFERENCIA. Tipos: recebimento, reembolso, custo_fixo ou custo_variavel. Guarde o comprovante de modo privado; a referência evita lançamento repetido. Não registre o preço proposto como pagamento. O relatório é de caixa. MRR, conversão e lucro comprovado exigem dados de contratos, funil e conciliação humana.

Em caso de queda, reabra o mesmo banco e rode run. Uma etapa em falha exibe job e mensagem em list. Corrija a causa e execute operate.py retry ID_DO_JOB seguido de run. O backup inclui dados, decisões, caixa, plugins e materiais. O código deve ser versionado à parte. Para recuperação, restaure em destino novo, valide list e export, e use o caminho recuperado em --db. Nunca sobrescreva a única cópia.
