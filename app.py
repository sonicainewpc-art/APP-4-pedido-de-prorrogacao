import streamlit as st

# --- SISTEMA DE CONTROLO DE ACESSO ---
# Defina a senha que deseja (exemplo: "Sonic2026")
SENHA_CORRETA = "Sonic2026"

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

def check_password():
    if st.session_state.autenticado:
        return True

    st.title("🔐 Acesso Restrito")
    st.warning("Esta ferramenta precisa da autorização explícita do seu autor (SonicAI) para o seu uso profissional.")

    password = st.text_input("Introduza a senha de acesso:", type="password")
    if st.button("Entrar"):
        if password == SENHA_CORRETA:
            st.session_state.autenticado = True
            st.rerun() # Recarrega a página para liberar a app
        else:
            st.error("Senha incorreta. Solicite acesso ao SonicAI.")
    return False

if not check_password():
    st.stop() # Para a execução aqui e não mostra o resto da app
# --- FIM DO SISTEMA DE ACESSO ---

import streamlit as st
import pandas as pd
from datetime import datetime, date
from fpdf import FPDF
import base64

# --- CONFIGURAÇÕES DE PÁGINA ---
st.set_page_config(page_title="MFOP - Gestor de Prorrogações", layout="wide", page_icon="🏗️")

# --- ESTLIZAÇÃO CSS ---
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stAlert { background-color: #fff; border-left: 5px solid #ff4b4b; }
    .report-box { padding: 20px; border: 1px solid #ddd; border-radius: 10px; background-color: white; }
    </style>
    """, unsafe_allow_html=True)

# --- FUNÇÕES DE APOIO ---
def calculate_days_diff(d1, d2):
    return (d2 - d1).days

def generate_pdf(data):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="NOTA TÉCNICA DE PRORROGAÇÃO DE PRAZO", ln=True, align='C')
    pdf.ln(10)

    pdf.set_font("Arial", size=12)
    # Secção 1 e 2
    pdf.cell(200, 10, txt=f"Obra: {data['obra']}", ln=True)
    pdf.cell(200, 10, txt=f"Contrato: {data['contrato']}", ln=True)
    pdf.cell(200, 10, txt=f"Empreiteiro: {data['empreiteiro']}", ln=True)
    pdf.ln(5)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="2. Verificação de Admissibilidade", ln=True)
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt=f"Data do Pedido: {data['data_pedido']}", ln=True)
    pdf.cell(200, 10, txt=f"Data Fim Contratual: {data['data_fim']}", ln=True)
    pdf.cell(200, 10, txt=f"Intervalo: {data['diff_days']} dias", ln=True)
    pdf.cell(200, 10, txt=f"Status: {data['admissibilidade']}", ln=True)
    pdf.ln(5)

    # Secção 3 e 4
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="3. Análise Técnica e Quantificação", ln=True)
    pdf.set_font("Arial", size=12)

    for event in data['eventos']:
        pdf.cell(200, 8, txt=f"- {event['nome']}: {event['dias_aceites']} dias aceites (Robustez: {event['robustez']})", ln=True)

    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt=f"Total de Dias Propostos para Prorrogação: {data['total_dias']}", ln=True)

    return pdf.output(dest='S').encode('latin-1')

# --- INTERFACE STREAMLIT ---
st.title("🏗️ MFOP - Sistema de Análise de Prorrogações")
st.info("Este sistema segue o Procedimento Interno PI-01 do Manual de Fiscalização de Obras Públicas.")

tabs = st.tabs(["📋 Admissibilidade", "📂 Documentação", "🛠️ Análise Técnica", "📄 Nota Técnica"])

# --- TAB 1: ADMISSIBILIDADE ---
with tabs[0]:
    st.header("Identificação e Admissibilidade")
    col1, col2 = st.columns(2)
    with col1:
        obra = st.text_input("Nome da Empreitada")
        contrato = st.text_input("Número do Contrato")
        empreiteiro = st.text_input("Nome do Empreiteiro")
    with col2:
        data_fim = st.date_input("Data de Fim Contratual", value=date.today())
        data_pedido = st.date_input("Data de Receção do Pedido", value=date.today())

    diff_days = calculate_days_diff(data_pedido, data_fim)

    st.subheader("Resultado da Verificação")
    if diff_days >= 30:
        st.success(f"✅ Pedido Admissível. Antecedência de {diff_days} dias.")
        admissibilidade = "Admissível"
    else:
        st.error(f"⚠️ Pedido Intempestivo. Antecedência de apenas {diff_days} dias (Mínimo: 30).")
        admissibilidade = "Intempestivo"

# --- TAB 2: DOCUMENTAÇÃO ---
with tabs[1]:
    st.header("Checklist de Documentação Obrigatória")
    docs = [
        "Pedido Formal de Prorrogação", "Memória Justificativa", "Plano de Trabalhos Revisto",
        "Cronograma Comparativo", "Mapa de Quantificação", "Dados IPMA (se aplicável)",
        "Registo Fotográfico", "Estudo Geotécnico (se aplicável)", "Livro de Obra",
        "Atas de Reunião", "Correspondência"
    ]

    doc_status = {}
    for doc in docs:
        doc_status[doc] = st.checkbox(doc, key=f"doc_{doc}")

    percent = (sum(doc_status.values()) / len(docs)) * 100
    st.progress(percent / 100)
    st.write(f"Conformidade Documental: {percent:.1f}%")

# --- TAB 3: ANÁLISE TÉCNICA ---
with tabs[2]:
    st.header("Análise de Fundamentos")

    # Interface para adicionar eventos
    if 'eventos' not in st.session_state:
        st.session_state.eventos = []

    with st.form("novo_evento"):
        col_ev1, col_ev2, col_ev3 = st.columns([3, 2, 2])
        nome_evento = col_ev1.text_input("Fundamento (Ex: Pluviosidade)")
        dias_reclamados = col_ev2.number_input("Dias Reclamados", min_value=0, step=1)
        robustez = col_ev3.selectbox("Robustez da Prova", ["Elevada", "Média", "Reduzida"])

        submitted = st.form_submit_button("Adicionar Evento")
        if submitted and nome_evento:
            st.session_state.eventos.append({
                "nome": nome_evento,
                "reclamados": dias_reclamados,
                "aceites": dias_reclamados, # Default, pode ser editado
                "robustez": robustez
            })

    if st.session_state.eventos:
        st.subheader("Tabela de Quantificação")
        df = pd.DataFrame(st.session_state.eventos)
        # Permitir edição da tabela para definir dias aceites
        edited_df = st.data_editor(df, num_rows="dynamic")
        st.session_state.eventos = edited_df.to_dict('records')

        total_aceites = edited_df['aceites'].sum()
        st.metric("Total de Dias Aceites", f"{total_aceites} dias")

# --- TAB 4: NOTA TÉCNICA ---
with tabs[3]:
    st.header("Geração de Documento Final")

    final_data = {
        "obra": obra,
        "contrato": contrato,
        "empreiteiro": empreiteiro,
        "data_pedido": data_pedido,
        "data_fim": data_fim,
        "diff_days": diff_days,
        "admissibilidade": admissibilidade,
        "eventos": st.session_state.get('eventos', []),
        "total_dias": sum([e['aceites'] for e in st.session_state.get('eventos', [])])
    }

    if st.button("🚀 Gerar Nota Técnica PDF"):
        try:
            pdf_bytes = generate_pdf(final_data)
            base64_pdf = base64.b64encode(pdf_bytes).decode('utf-8')
            href = f'<a href="data:application/pdf;base64,{base64_pdf}" download="Nota_Tecnica.pdf">Clique aqui para descarregar o PDF</a>'
            st.markdown(href, unsafe_allow_html=True)
            st.success("PDF Gerado com Sucesso!")
        except Exception as e:
            st.error(f"Erro na geração do PDF: {e}")