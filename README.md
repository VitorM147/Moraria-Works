# Moraria Works · Zero Cost
Escritório local para transformar uma demanda documentada em um piloto comercial revisável. O presidente decide sobre cada versão. A primeira entrega é um conciliador de vendas e extratos CSV. Os materiais são seus para avaliar, adaptar e distribuir após aprovação.

## Executar no Windows
Extraia o ZIP, entre na pasta que contém este README e abra o PowerShell. Requisitos: Python 3.10 ou superior com SQLite 3.35+ e o launcher py. Se o Python estiver disponível como python, substitua py -3 por python. O núcleo usa a biblioteca padrão.

```powershell
py -3 operate.py init
py -3 operate.py new
py -3 operate.py run
py -3 operate.py office
```

Abra http://127.0.0.1:8765. Expanda os cinco materiais do experimento, confira os quatro registros sintéticos e registre sua decisão. Cada chamada a new cria um experimento. Para reiniciar, execute apenas office e, quando houver trabalho, run. Em Linux/WSL, use python3. O worker opcional atende novas tarefas continuamente em outro terminal com python3 worker.py.

## O que abrir primeiro
- **examples/entrega-verificada/** contém os arquivos produzidos pela execução verificada. Abra demonstracao.json para inspecionar os resultados.
- **RUNBOOK.md** contém comandos de operação, restauração e uso opcional das IAs.
- **ARCHITECTURE.md** compara os três desenhos e explica o fluxo de aprovação.
- **RESEARCH.md** registra as ferramentas consultadas e lacunas de medição.
- **COSTS.md**, **SECURITY.md** e **AGENTS.md** definem custo, fronteiras e responsabilidades.
- **VALIDATION.md** registra o que foi executado e o que depende do seu computador.
- **workflows/** contém o experimento inicial e as regras de expansão.

O núcleo funciona sem conta, Docker ou API. A execução padrão usa três funções determinísticas. Para pareceres por modelos há um adaptador local opcional para Ollama e uma fila manual para contas existentes. A aprovação libera o material internamente. O envio ao comprador continua a cargo do presidente.
