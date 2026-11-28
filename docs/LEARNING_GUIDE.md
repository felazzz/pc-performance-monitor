# Guia de aprendizado — PC Performance Monitor

## Fluxo

A aplicação Streamlit cria um objeto `Monitor` quando você clica em Iniciar. Uma thread secundária consulta o psutil no intervalo escolhido e adiciona leituras a uma fila limitada. O painel atualiza a cada dois segundos, lê uma cópia segura do histórico e exibe indicadores, gráfico, processos e download. Parar sinaliza um `Event` e aguarda a thread terminar. Se o painel deixar de enviar sinais de atividade, a coleta encerra automaticamente depois de um tempo; ao encerrar o processo Python, a thread daemon também termina.

## Arquivos e funções

`app.py` contém os controles e a função `dashboard`. `src/monitor.py` define `Monitor`: `start` inicia uma única thread; `stop` sinaliza e aguarda; `_run` coleta; `_read_processes` calcula consumo por processo; `snapshot` copia dados sob um `Lock`; `heartbeat` registra atividade da interface. `tests/test_monitor.py` testa limites, início/parada e disco inacessível. `requirements.txt` lista dependências e `.streamlit/config.toml` define o tema.

## Conceitos

Psutil fornece informações de CPU, memória, disco e processos sem modificá-los. Pandas transforma a lista de leituras em tabela e CSV. Streamlit cria interface e atualiza o fragmento. `threading.Event.wait` permite interromper a espera sem aguardar todo o intervalo; `Lock` protege dados compartilhados. `deque(maxlen=10000)` limita o uso de memória. `time.monotonic` mede intervalos sem depender de ajustes do relógio. CPU total precisa de duas leituras; por processo, a diferença do tempo de CPU é dividida pelo tempo decorrido e multiplicada por 100. Em vários núcleos pode ultrapassar 100%. Memória residente é a RAM ocupada pelo processo. Espaço em disco ocupado não é velocidade de disco. Exceções de acesso são informadas; não inventamos valores.

## Como modificar

Para incluir uma métrica, acrescente sua leitura em `_run`, mostre-a em `dashboard` e teste o caso em que está indisponível. Não use funções que modifiquem processos. Execute `python -m pytest` no ambiente virtual. Cuidado com concorrência: não compartilhe estruturas mutáveis sem proteção.

## Perguntas de entrevista

1. Por que medir CPU durante um intervalo? É uma diferença entre amostras, não um valor instantâneo.
2. Para que serve o `Lock`? Evita acesso simultâneo inconsistente ao histórico.
3. Por que usar `Event.wait`? Permite uma parada rápida mesmo durante a espera.
4. Por que um processo pode superar 100% de CPU? Pode usar mais de um núcleo.
5. O que acontece se o acesso a um processo for negado? Ele é omitido e a interface informa a limitação.
6. Por que limitar o histórico? Para não crescer indefinidamente em memória.

## Exercícios sem IA

1. Explique o caminho do clique em Iniciar até a primeira linha no CSV.
2. Modifique o limite do histórico e teste o comportamento.
3. Acrescente um indicador de memória disponível em GiB e teste-o.
4. Compare o painel com o Gerenciador de Tarefas, lembrando que intervalos podem diferir.
5. Desenhe o ciclo de vida da thread e explique por que a espera é interrompível.
