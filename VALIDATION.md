# Validação da versão 0.2
Ambiente de teste: Linux x86-64, 9 CPUs lógicas visíveis, 9,7 GiB de memória visível, volume de 20 GiB com cerca de 18 GiB livres, Python 3.12.16. Git, Node e executável Codex presentes. Docker, Claude Code e Ollama não foram encontrados no PATH. O PC Windows do proprietário não foi inspecionado.

A execução do piloto gerou três etapas e cinco arquivos internos. Os arquivos da pasta examples/entrega-verificada foram exportados do banco após a execução, sem redação manual posterior. Uma medição isolada de run levou 0,061 s de relógio e atingiu cerca de 15,9 MiB de RSS de pico. O tamanho da amostra foi quatro referências; estes números não dimensionam dados de produção nem inferência de modelo.

## Testes reproduzíveis
Executar python3 -m unittest discover -s tests -v na raiz. A suíte cobre persistência da fila v0.1, entrada vazia, concorrência entre três consumidores, transferência entre etapas, falha e retomada, limite de cinco experimentos, validação de CSV, integridade de aprovação, revisão, versões de plugin, importação idempotente de RSS, notas, caixa e fluxo HTTP com token. O teste HTTP abre um servidor local, aprova, rejeita reenvio de decisão, fecha o processo, faz backup, restaura e exporta novamente. A transferência entre dois papéis do modelo foi testada com resposta controlada.

## Limites observados
A execução da fábrica de ativos e a conferência dos quatro estados foram reais, com insumos sintéticos. A comprovação de duas inferências reais depende de instalar um modelo local no computador do proprietário. Integração direta com assinatura, limite real por conta, Grok Bot, Paperclip, Habblaud, PowerShell nativo, infraestrutura cloud e operação por 24 horas não foram testados. Testamos ingestão do RSS com fixture; disponibilidade do endpoint na rede do usuário pode variar.

O escritório é local e o banco pertence a um operador. O sistema mantém caixa e materiais verificáveis. Recursos futuros incluem CRM de clientes/contratos para MRR e conversão, controle multiusuário, integrações autenticadas por canal e autosseleção de novos negócios. A empresa não tem venda registrada nem receita comprovada. O primeiro passo comercial que depende de decisão é aprovar, revisar ou rejeitar a oferta piloto.
