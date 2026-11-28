"""Local read-only performance dashboard."""
import os
import pandas as pd
import streamlit as st
from src.monitor import Monitor

st.set_page_config(page_title='PC Performance Monitor', page_icon='◉', layout='wide')
st.title('◉ PC Performance Monitor')
st.caption('Leitura local de CPU, memória e armazenamento. Nenhum processo é encerrado ou alterado.')
if 'monitor' not in st.session_state:
    st.session_state.monitor = None
monitor = st.session_state.monitor
with st.sidebar:
    st.header('Coleta')
    interval = st.number_input('Intervalo (segundos)', min_value=1, max_value=60, value=3, disabled=bool(monitor and monitor.running))
    default_path = os.environ.get('SystemDrive', 'C:') + os.sep if os.name == 'nt' else '/'
    path = st.text_input('Unidade ou caminho para armazenamento', value=default_path, disabled=bool(monitor and monitor.running))
    st.caption('A alteração de intervalo ou unidade vale na próxima coleta iniciada.')
    cpu_limit = st.slider('Alerta de CPU (%)', 1, 100, 85)
    ram_limit = st.slider('Alerta de RAM (%)', 1, 100, 85)
    disk_limit = st.slider('Alerta de armazenamento (%)', 1, 100, 90)
    col1,col2 = st.columns(2)
    if col1.button('Iniciar', disabled=bool(monitor and monitor.running)):
        if not os.path.exists(path):
            st.error('O caminho da unidade não existe ou não está acessível.')
        else:
            # Preserve history by restarting the same monitor only if settings match.
            if monitor is None or monitor.interval != interval or monitor.disk_path != path:
                monitor = Monitor(interval, path)
                st.session_state.monitor = monitor
            monitor.start()
            st.rerun()
    if col2.button('Parar', disabled=not bool(monitor and monitor.running)):
        if monitor.stop():
            st.rerun()
        else:
            st.error('A coleta ainda está encerrando; aguarde e tente novamente.')
    st.caption('Ao mudar intervalo ou unidade, uma nova coleta inicia com histórico vazio. Exporte antes de trocar.')

@st.fragment(run_every=2)
def dashboard():
    current = st.session_state.monitor
    if current is None:
        st.info('Configure a unidade e clique em Iniciar. A primeira leitura chega após um intervalo.')
        return
    current.heartbeat()
    history, processes, messages = current.snapshot()
    st.write('● Em coleta' if current.running else '■ Coleta parada')
    if not history:
        st.info('Aguardando a primeira leitura; a CPU precisa de um intervalo para ser calculada.')
        return
    latest = history[-1]
    st.caption(f"Última leitura: {latest['timestamp']} · Unidade: {current.disk_path} · {len(history)} amostras (máximo 10.000)")
    columns = st.columns(3)
    for col, label, key, limit in zip(columns, ['CPU', 'Memória RAM', 'Armazenamento'], ['cpu_percent','ram_percent','disk_percent'], [cpu_limit,ram_limit,disk_limit]):
        value = latest[key]
        col.metric(label, f'{value:.1f}%' if value is not None else 'Indisponível')
        if value is not None and value >= limit:
            col.warning(f'{label} atingiu {limit}% ou mais.')
    for message in messages:
        st.warning(message)
    table = pd.DataFrame(history)
    st.subheader('Histórico de utilização')
    chart = table.copy()
    chart['timestamp'] = pd.to_datetime(chart['timestamp'], utc=True)
    chart = chart.set_index('timestamp')[['cpu_percent','ram_percent','disk_percent']]
    st.line_chart(chart, color=['#197c94','#ed9850','#7d66b5'])
    st.caption('Armazenamento indica espaço ocupado, não atividade de leitura/gravação. Os alertas são visuais e refletem a leitura mais recente.')
    st.subheader('Processos com maior consumo')
    st.caption('CPU por processo usa variação de tempo de CPU; pode ultrapassar 100% em sistemas com vários núcleos. Valores ausentes indicam que não houve duas leituras comparáveis.')
    process_df = pd.DataFrame(processes)
    if process_df.empty:
        st.info('Dados de processos indisponíveis nesta leitura.')
    else:
        a,b=st.columns(2)
        with a:
            st.write('Maior RAM residente')
            st.dataframe(process_df.nlargest(10, 'RAM MiB'), hide_index=True, width='stretch')
        with b:
            st.write('Maior CPU')
            cpu_df = process_df.dropna(subset=['CPU %'])
            if cpu_df.empty: st.info('Aguardando segunda leitura dos processos.')
            else: st.dataframe(cpu_df.nlargest(10, 'CPU %'), hide_index=True, width='stretch')
    st.download_button('Baixar histórico CSV', table.to_csv(index=False).encode('utf-8-sig'), 'historico_pc.csv', 'text/csv')
    st.caption('O histórico fica somente na memória desta sessão. Exporte antes de fechar a aplicação.')

dashboard()
