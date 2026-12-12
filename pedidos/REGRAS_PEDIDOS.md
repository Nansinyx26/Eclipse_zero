# Regras do projeto do jogo

## Regra principal
Todo pedido de mudança no jogo, enviado no chat ou salvo em `pedidos/`, deve ser **implementado no código do jogo**. Ler, resumir ou planejar não conta como concluído.

## Onde ficam os pedidos
- `pedidos/*.md`: um arquivo por funcionalidade, correção ou mudança.
- `pedidos/STATUS.md`: controle do andamento. Crie se não existir.
- Pedido feito no chat: antes de implementar, salve em `pedidos/AAAA-MM-DD-nome-curto.md` com o texto original.
- Arquivos `.md` fora de `pedidos/` (README, bibliotecas) são referência, não pedidos.
- Perguntas e conversas não são pedidos. Arquivos em `pedidos/ideias/` são rascunhos e não devem ser implementados.

## Fluxo obrigatório
1. No início da tarefa, leia `STATUS.md` e liste os arquivos de `pedidos/`. Arquivo novo ou alterado desde a implementação entra como PENDENTE.
2. Quebre cada pedido em itens verificáveis e registre no `STATUS.md`.
3. Examine o código existente antes de alterar.
4. Implemente um pedido por vez, do mais antigo ao mais novo, salvo ordem diferente.
5. Conecte tudo ao jogo: a mudança precisa aparecer ou funcionar durante uma partida (cena, menu, controles, loop, save etc.).
6. Teste: rode o build e os testes do projeto e corrija os erros.
7. Atualize o `STATUS.md` e passe ao próximo pendente.

## Definição de CONCLUÍDO
Um item só é CONCLUÍDO quando:
- o código existe e é de fato usado pelo jogo;
- o build roda sem erros novos;
- há uma evidência: teste executado ou passos para conferir no jogo.

## Proibido
- Deixar `TODO`, função vazia, dado falso ou "implementar depois" e marcar como concluído.
- Entregar só explicação, plano ou trecho de código no chat.
- Ignorar partes de um pedido ou simplificar sem avisar.
- Apagar ou reescrever o texto de um pedido para parecer cumprido.
- Quebrar funcionalidades que já funcionam.

## Quando houver problema
- Pedidos em conflito: pergunte qual vale.
- Pedido vago: faça uma pergunta objetiva, marque como BLOQUEADO e siga com os outros.
- Falta de arte, som, chave ou ferramenta: faça o que for possível, marque como PARCIAL e diga exatamente o que falta.
- Ação destrutiva (apagar saves, remover sistemas, trocar de engine): peça confirmação.

## Formato do STATUS.md
| Pedido | Item | Status | Está no jogo? | Como conferir |
|---|---|---|---|---|
| 2026-12-10-pulo-duplo.md | Segundo pulo no ar | PENDENTE | Não | Apertar pulo duas vezes |

Status possíveis: PENDENTE, EM ANDAMENTO, CONCLUÍDO, PARCIAL, BLOQUEADO.
"Está no jogo?": Sim (conferido no código atual e testado), Não, ou Não verificado.

## Lista de tarefas para o usuário (sempre)
Use a lista de tarefas do Claude Code durante o trabalho, uma tarefa por item.

Mostre também no chat esta lista: ao começar, ao terminar cada item e na resposta final.

- 🔨 **Sendo implementado agora**
- ⏳ **Na fila**
- ✅ **Implementado e no jogo** (com o modo de conferir)
- 🧪 **Implementado, mas não verificado no jogo**
- ⚠️ **Parcial, bloqueado ou sumiu do jogo** (com o motivo)

A lista deve bater com o `STATUS.md` e incluir os itens de tarefas anteriores, não só os desta.
Antes de marcar ✅, confirme que o item continua no código atual. Se foi removido ou quebrou, volte para PENDENTE e avise.

## Resposta final de cada tarefa
Informe os arquivos alterados e como testar, seguidos da lista de tarefas completa. Se não conseguiu testar, diga isso claramente.
