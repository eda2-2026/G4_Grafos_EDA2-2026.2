# RouteSafe — Sistema de Rotas de Emergência

## Informações da Disciplina

**Disciplina:** Estruturas de Dados 2 — 2026.2  
**Professor:** Maurício Serrano  
**Trabalho:** Trabalho 4 — Grafos  
**Tema:** Busca em largura (BFS), busca em profundidade (DFS) e componentes conectados

## Alunos

| Matrícula | Nome |
|---|---|
| 23/1026699 | Eduarda Domingos Rodrigues |
| 23/1012316 | Yasmin Moreira do Nascimento |

## Descrição do projeto

Este projeto foi desenvolvido para a disciplina de **Estruturas de Dados 2** com o objetivo de aplicar algoritmos de grafos estudados em sala de aula à simulação de rotas de emergência.

A proposta consiste no **RouteSafe**, um sistema que representa uma rede de ruas e permite identificar caminhos até hospitais, simular interdições de vias e verificar quais locais permanecem acessíveis após os bloqueios.

O projeto utiliza os seguintes algoritmos:

- **Busca em largura (BFS):** encontra caminhos com o menor número de arestas a partir do ponto de origem e identifica os hospitais alcançáveis.
- **Busca em profundidade (DFS):** percorre os vértices acessíveis, explorando cada ramo antes de retornar aos demais.
- **Componentes conectados:** utiliza a DFS para identificar grupos de vértices conectados entre si, inclusive regiões isoladas após interdições.

Os algoritmos foram implementados em Python, sem bibliotecas externas de grafos. A rede viária é representada por um grafo não direcionado e não ponderado, utilizando listas de adjacências.

A interface permite selecionar um ponto de partida, escolher um hospital ou utilizar a seleção automática, bloquear e liberar vias e visualizar os resultados dos algoritmos. O caminho encontrado é destacado na representação gráfica da rede.

## Vídeo de Apresentação

[Link do vídeo de apresentação de cinco minutos: **a inserir após a gravação pela dupla**.](https://youtu.be/Ej7nHKJTC-I)

## Problema abordado

### Rotas de emergência e interdição de vias

Em situações de interdição de ruas, determinados caminhos até hospitais podem deixar de estar disponíveis. O problema abordado consiste em representar essas conexões por meio de um grafo e verificar quais caminhos continuam possíveis após alterações na rede.

O projeto utiliza uma rede viária fictícia, armazenada no arquivo `data/rede.json`, composta por **9 vértices, 12 arestas e 2 hospitais**.

Na representação utilizada:

- os vértices correspondem a locais, cruzamentos e hospitais;
- as arestas representam trechos de ruas que conectam dois locais;
- as conexões são bidirecionais;
- as interdições impedem a utilização das arestas selecionadas durante as buscas.

O Hospital Norte e o Hospital Sul representam os destinos de atendimento disponíveis no cenário demonstrativo.

Como o grafo não possui pesos, todos os trechos têm o mesmo custo para fins de busca. Assim, a rota encontrada possui o menor número de trechos, e não necessariamente a menor distância em quilômetros ou o menor tempo de deslocamento.

### Representação do grafo

A rede é armazenada por meio de um dicionário de listas de adjacências. Cada vértice possui uma lista contendo os vértices diretamente conectados a ele.

As vias interditadas são armazenadas em um conjunto separado. Quando uma busca é realizada, as conexões bloqueadas são desconsideradas, sem alterar permanentemente os dados originais da rede.

### Busca em largura (BFS)

A BFS utiliza uma fila FIFO para visitar os vértices por níveis, começando pelo ponto de origem. Durante a busca, são registrados os vértices visitados, seus níveis e seus predecessores.

Os predecessores permitem reconstruir o caminho entre a origem e o hospital selecionado. Na seleção automática, o sistema escolhe o hospital alcançável com o menor nível de busca. Em caso de empate, utiliza o identificador do hospital como critério de desempate.

### Busca em profundidade (DFS) e componentes conectados

A DFS utiliza uma pilha de iteradores de vizinhos e um conjunto de vértices visitados. Dessa forma, explora os caminhos em profundidade sem visitar repetidamente o mesmo vértice.

Para identificar os componentes conectados, o sistema percorre todos os vértices da rede e inicia uma DFS sempre que encontra um vértice ainda não visitado. Cada nova busca identifica um grupo de locais conectados entre si pelas vias disponíveis.

Esse procedimento permite verificar se as interdições dividiram a rede em regiões desconectadas.

### Comparação entre BFS e DFS

A aplicação compara os dois algoritmos no mesmo grafo, com a mesma origem, o mesmo hospital de destino e os mesmos bloqueios. Na seleção automática, o destino é definido pela BFS antes da comparação. As duas buscas percorrem todos os vértices alcançáveis e registram os predecessores para reconstruir o caminho até o destino.

A tabela apresenta o caminho encontrado, a quantidade de trechos, o número de vértices visitados, a complexidade e o tempo mediano. É possível alternar a rota exibida no mapa: verde para BFS e roxa para DFS.

Para medir o tempo, cada algoritmo realiza uma execução inicial, seguida de sete rodadas de 100 execuções. A ordem dos algoritmos é alternada entre rodadas. O sistema calcula a média por execução dentro de cada rodada e apresenta a mediana dessas sete médias em microssegundos (µs). As medições incluem a busca e a reconstrução do caminho, mas excluem a preparação do grafo, a escolha do destino, o cálculo de componentes, a comunicação com a API e a renderização. A rede pequena e o ambiente de execução influenciam as medições; não há garantia de que um algoritmo sempre seja mais rápido.

Por exemplo, com origem A e interdição B–C, na seleção automática ambos usam o Hospital Sul (F):

| Algoritmo | Caminho | Trechos | Vértices visitados |
|---|---|---|---|
| BFS | A → B → E → F | 3 | 9 |
| DFS | A → B → E → D → G → H → I → F | 7 | 9 |

A DFS encontra um caminho válido por meio de sua árvore de busca, mas não garante a menor quantidade de trechos. A BFS garante o menor número de arestas neste grafo não ponderado. Como as buscas são completas, ambas visitam o mesmo conjunto de vértices alcançáveis.

### Cenários de simulação

A aplicação permite observar o comportamento dos algoritmos em diferentes situações:

| Cenário | Resultado esperado |
|---|---|
| Origem na Praça Central, sem interdições | Rota até o Hospital Norte: A → B → C, com 2 trechos. |
| Interdição da via B–C | Rota alternativa até o Hospital Sul: A → B → E → F, com 3 trechos. |
| Interdição das vias A–B e A–D, sem outros bloqueios | Praça Central isolada, nenhum hospital alcançável e 2 componentes conectados. |
| Liberação de todas as vias | Rede novamente conectada, com 1 componente. |

O usuário pode selecionar qualquer local como origem, escolher manualmente o hospital desejado e alterar os bloqueios pela própria interface. Os resultados são recalculados conforme o cenário selecionado.

## Guia de instalação

O projeto utiliza um servidor local desenvolvido em **Python** e uma interface em **HTML, CSS e JavaScript**, com SVG para a representação visual do grafo.

### Dependências do projeto

- Python 3.10 ou superior.
- Navegador atualizado.
- Git, caso o projeto seja obtido por clonagem.

O servidor e os algoritmos utilizam módulos da biblioteca padrão do Python. Portanto, **não é necessário instalar bibliotecas externas**.

### Como executar o projeto

Clone o repositório utilizando o endereço do projeto na organização da disciplina:

```bash
git clone https://github.com/eda2-2026/G4_Grafos_EDA2-2026.2.git
```

Entre na pasta do repositório clonado, onde se encontra o arquivo `app.py`, e execute a aplicação:

```bash
python app.py
```

No Windows, caso o comando `python` não esteja disponível, utilize:

```powershell
py app.py
```

No Linux ou macOS, utilize:

```bash
python3 app.py
```

Após iniciar o servidor, abra no navegador:

```text
http://127.0.0.1:8000
```

Mantenha o terminal aberto enquanto utiliza a aplicação. Para encerrar o servidor, pressione **Ctrl+C**.

A aplicação funciona localmente, sem necessidade de acesso à internet. Os dados da rede são carregados a partir do arquivo `data/rede.json`. As interdições são mantidas durante a utilização da página e descartadas ao recarregá-la ou limpar os bloqueios.

### Testes automatizados

Os testes foram desenvolvidos utilizando o módulo `unittest` do Python. Para executá-los, utilize:

```bash
python -m unittest discover -s tests -v
```

Os 25 testes abrangem a busca em largura, a busca em profundidade, a reconstrução de caminhos, os componentes conectados e a integração dos algoritmos com as regras de simulação.

### Interface principal

A interface permite selecionar o ponto de partida e o hospital de destino, visualizar a rede viária e consultar os resultados das buscas.

![Interface principal do RouteSafe](assets/interf_principal.png)

### Interdição de vias

O sistema permite bloquear uma conexão e visualizar o caminho alternativo até um hospital alcançável.

![Interdição de vias](assets/interdicao.png)

### Componentes conectados

Quando uma região é isolada, a aplicação apresenta os locais inalcançáveis e os componentes conectados resultantes.

![Componentes conectados](assets/component_conect.png)

## Conclusões

O projeto permite aplicar a busca em largura, a busca em profundidade e a identificação de componentes conectados a um problema de acessibilidade em uma rede de ruas.

| Algoritmo | Complexidade temporal | Espaço auxiliar | Aplicação no projeto |
|---|---|---|---|
| BFS | O(V + E) | O(V) | Identificar locais alcançáveis e caminhos com menos trechos. |
| DFS | O(V + E) | O(V) | Percorrer os vértices acessíveis a partir da origem. |
| Componentes conectados | O(V + E) | O(V) | Identificar grupos de locais conectados. |

Nessa análise, V representa o número de vértices e E representa o número de arestas. As complexidades consideram o grafo representado por listas de adjacências e os bloqueios armazenados em um conjunto já construído. O armazenamento do grafo ocupa O(V + E).

A BFS é adequada para encontrar caminhos mínimos em número de arestas em grafos não ponderados, pois visita os vértices por níveis. A DFS, por sua vez, permite analisar a conectividade da rede e identificar os componentes conectados após as interdições.

A combinação desses algoritmos demonstra como estruturas de dados e técnicas de busca podem auxiliar na análise de redes viárias e na identificação de alternativas de deslocamento.

A aplicação utiliza dados fictícios e não considera distâncias geográficas, trânsito, tempo de deslocamento, riscos ou ruas de mão única. Por isso, foi desenvolvida para demonstração acadêmica e não deve ser utilizada para orientar o atendimento de emergências reais.

## Referências

- SERRANO, Maurício. **Grafos, Matriz e Lista de Adjacências; BFS; DFS; Tipos de Busca; Componentes Conectados.** Materiais disponibilizados na disciplina de Estruturas de Dados 2 — 2026.2.
