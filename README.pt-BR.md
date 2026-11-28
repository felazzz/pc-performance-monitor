# PC Performance Monitor

Painel local de leitura de CPU, memória, capacidade de armazenamento e processos que mais consomem recursos. Voltado inicialmente ao Windows, usa `psutil` e não encerra processos nem altera configurações do sistema.


![Initial screen](assets/start.jpg)

## Funcionalidades

Início e parada explícitos, intervalo de 1 a 60 segundos, escolha da unidade, CPU e RAM, espaço ocupado, processos por memória e CPU, gráfico de histórico, limites configuráveis de alerta visual e exportação CSV. Dados inacessíveis são informados e não são simulados.

## Instalação no Windows

Instale Python 3.12 ou superior e execute nesta pasta no PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o endereço local informado. Para os testes: `.\.venv\Scripts\python.exe -m pytest`.

## Uso

Escolha a unidade e o intervalo, ajuste os limites e clique em **Iniciar**. A primeira leitura chega após um intervalo. Confira gráficos e processos, baixe o histórico e clique em **Parar**. As métricas pertencem ao computador que executa o servidor, que pode ser diferente do computador do navegador. Não há métricas demonstrativas fabricadas.

## Limitações

O histórico fica em memória, limitado às 10.000 leituras mais recentes, e é perdido ao encerrar a sessão. Mudar intervalo ou unidade inicia um histórico novo; exporte antes. A rotina para ao deixar de receber sinais do painel, ao clicar em Parar ou ao encerrar o servidor; suspensão do navegador pode interromper a coleta. Alertas são visuais, baseados apenas na leitura mais recente e não enviam notificações do sistema. Armazenamento indica capacidade ocupada, não velocidade de leitura/gravação. CPU por processo usa variação de tempo de CPU, pode superar 100% em múltiplos núcleos e pode estar ausente para processos novos ou inacessíveis. Nomes de processos e métricas podem ser sensíveis; revise o CSV antes de compartilhar. GPU, temperatura e sensores de hardware não são incluídos. Algumas leituras dependem das permissões e do sistema operacional. A própria coleta consome algum recurso.

## Estrutura

`app.py`: interface; `src/monitor.py`: coleta, sincronização e ciclo de vida; `tests/`: testes; `docs/LEARNING_GUIDE.md`: explicação educacional.

## Melhorias futuras

Armazenamento persistente local, histórico individual por processo e notificações opcionais.

## Licença

Nenhuma licença está atualmente disponível. Entre em contato com o responsável pelo repositório para obter permissão de reutilização do código.

O processo ocioso do sistema (PID 0) é excluído no Windows; o tempo de coleta pode tornar os intervalos reais maiores que o configurado.
