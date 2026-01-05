import streamlit as st
import pandas as pd
from datetime import datetime
import utils
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------------------
# 1. Config & Styling
# -----------------------------------------------------------------------------
st.set_page_config(page_title="FleetAI Manager", layout="wide")
# Custom CSS for Professional Enterprise Look (Structural Only)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Headers */
    h1, h2, h3 {
        font-weight: 600 !important;
    }

    /* Cards (Containers) */
    [data-testid="stVerticalBlock"] > [style*="flex-direction: column;"] > [data-testid="stVerticalBlock"] {
        background-color: transparent;
    }

    /* Metric Cards - Adaptive */
    [data-testid="stMetric"] {
        padding: 20px;
        border-radius: 8px;
        border: 1px solid rgba(128, 128, 128, 0.2);
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }

    /* Buttons */
    .stButton button {
        border-radius: 6px;
        font-weight: 500;
    }

    /* Hide Streamlit Elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
# -----------------------------------------------------------------------------
# 2. State Management
# -----------------------------------------------------------------------------
if "mock_data" not in st.session_state:
    st.session_state.mock_data = {
        "numero_nota": "123456",
        "chave_acesso": "35210100000000000000550010000000001000000000",
        "data_hora": datetime.now(),
        "cnpj": "00.000.000/0001-99",
        "nome_fantasia": "POSTO EXEMPLO LTDA",
        "cidade_uf": "Sao Paulo/SP",
        "placa": "ABC1D23",
        "motorista": "Joao da Silva",
        "km_atual": 10500,
        "km_anterior": 10000,
        "valor_total": 250.00,
        "impostos_input": "10.50, 5.00",
        "tipo_combustivel": "Gasolina"
    }


def update_mock_data():
    st.session_state.mock_data = utils.generate_mock_receipt()


def update_demo_data(plate_num=""):
    st.session_state.mock_data = utils.get_demo_receipt_data(plate_num)


# Initialize History Data Globally
if "df_history" not in st.session_state:
    st.session_state.df_history = pd.DataFrame(utils.generate_mock_history(100))
# -----------------------------------------------------------------------------
# 3. Application Layout
# -----------------------------------------------------------------------------
# Sidebar Navigation
with st.sidebar:
    st.markdown("### FleetAI Manager")
    app_mode = st.radio("Navegação", ["Processamento OCR", "Business Intelligence"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("v1.0.0 Enterprise")
# Header
st.title("FleetAI Manager")
st.markdown("Central de Automação Logística e Controle de Frota")
st.markdown("---")
# --- MODULE 1: OCR PROCESSING ---
if app_mode == "Processamento OCR":

    st.markdown("### 1. Identificação e Evidências")

    # Pre-upload Inputs
    with st.container(border=True):
        st.subheader("Dados Iniciais")
        col_i1, col_i2 = st.columns(2)
        with col_i1:
            input_motorista = st.text_input("Nome do Condutor", placeholder="Digite o nome COMPLETO")
        with col_i2:
            input_placa = st.text_input("Placa do Veículo", placeholder="AAA-0000")
    if not input_motorista or not input_placa:
        st.warning("⚠️ Identifique o motorista e a placa para liberar o upload.")
    else:
        st.info("Para garantir a integridade, faça o upload das 3 evidências obrigatórias.")

        # Triple Upload Columns
        u1, u2, u3 = st.columns(3)

        with u1:
            with st.container(border=True):
                st.markdown("**1. Nota Fiscal**")
                up_receipt = st.file_uploader("Recibo/NFC-e", type=["jpg", "png", "pdf"], key="up_rec")
                if up_receipt: st.success("Recebido ✅")
        with u2:
            with st.container(border=True):
                st.markdown("**2. Hodômetro**")
                up_odo = st.file_uploader("Foto do Painel", type=["jpg", "png"], key="up_odo")
                if up_odo: st.success("Recebido ✅")
        with u3:
            with st.container(border=True):
                st.markdown("**3. Bomba Abast.**")
                up_pump = st.file_uploader("Foto da Bomba", type=["jpg", "png"], key="up_pump")
                if up_pump: st.success("Recebido ✅")
        st.markdown("---")

        # Processing Button
        if st.button("🧩 Realizar Cruzamento de Dados (3-Way Match)", type="primary", use_container_width=True):
            if up_receipt or up_odo or up_pump:
                with st.spinner("Analisando Nota vs Bomba vs Hodômetro..."):
                    import time

                    time.sleep(2.0)

                    # Pass the plate to get the CORRECT demo data
                    update_demo_data(input_placa)

                    # Override with manual inputs (Force consistency where strictly needed,
                    # but prefer OCR data if available. For demo, we might want to show conflict
                    # but user asked to 'override' in previous turn?
                    # Actually, let's keep the OCR driver 'PATRICK' to show the system read the receipt,
                    # unless user explicitly wants the input to win.
                    # The prompt said 'Override with manual inputs' in my previous code.
                    # I will keep the override for Driver to respect 'Galuber',
                    # BUT the values (Money, KM) will come from the new logic.)
                    if input_motorista: st.session_state.mock_data["motorista"] = input_motorista
                    # Plate is already used to fetch logic, but let's ensure it matches input
                    if input_placa: st.session_state.mock_data["placa"] = input_placa.upper()

                st.toast("Match Confirmado! Dados validados com sucesso.")
                st.balloons()
            else:
                st.warning("⚠️ Modo Simulação: Carregue pelo menos um arquivo.")
                if st.button("🎲 Gerar Dados Aleatórios (Sem Arquivos)", use_container_width=True):
                    update_mock_data()
    st.markdown("### 2. Validação da Transação (Auditado)")

    # Master Lock Logic
    if "form_locked" not in st.session_state:
        st.session_state.form_locked = True

    with st.expander("🔓 Acesso Master (Editar Dados Bloqueados)"):
        master_pass = st.text_input("Senha de Administrador", type="password")
        if master_pass == "admin123":
            st.session_state.form_locked = False
            st.success("Modo de Edição: ATIVADO")
        elif master_pass:
            st.error("Senha Incorreta")
            st.session_state.form_locked = True
    disabled_state = st.session_state.form_locked
    with st.container(border=True):
        d = st.session_state.mock_data

        # Row 1
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**Dados Fiscais**")
            numero_nota = st.text_input("Número Nota", d["numero_nota"], disabled=disabled_state)
            cnpj = st.text_input("CNPJ Emissor", d["cnpj"], disabled=disabled_state)
            data_hora = st.date_input("Data Emissão",
                                      value=d["data_hora"] if isinstance(d["data_hora"],
                                                                         (datetime, pd.Timestamp)) else datetime.now(),
                                      disabled=disabled_state
                                      ).isoformat()
            endereco_posto = st.text_input("Endereço do Posto", d.get("endereco_posto", "Não identificado"),
                                           disabled=disabled_state)

        with col_b:
            st.markdown("**Detalhes da Frota**")
            placa = st.text_input("Placa Veículo", d["placa"], disabled=disabled_state)
            motorista = st.text_input("Motorista", d["motorista"], disabled=disabled_state)
            km_atual = st.number_input("KM Atual (Do Painel)", value=int(d["km_atual"]), disabled=disabled_state)
            km_anterior_db = st.number_input("KM Anterior (Ref. Banco)", value=int(d["km_anterior"]),
                                             disabled=True)  # Always locked logic
        st.write("")
        col_c, col_d = st.columns(2)
        with col_c:
            valor_total = st.number_input("Valor Total Bomba (R$)", value=float(d["valor_total"]),
                                          disabled=disabled_state)
            tipo_combustivel = st.selectbox("Combustível", ["Gasolina", "Etanol", "Diesel"],
                                            index=["Gasolina", "Etanol", "Diesel"].index(
                                                d.get("tipo_combustivel", "Gasolina")),
                                            disabled=disabled_state)
        with col_d:
            impostos_input = st.text_input("Impostos (Lei da Transparência)", d["impostos_input"],
                                           disabled=disabled_state)
            chave_acesso = st.text_input("Chave de Acesso", d["chave_acesso"], disabled=disabled_state)
        st.markdown("---")
        if st.button("✅ Aprovar e Registrar Transação", type="primary", use_container_width=True,
                     disabled=False):  # Action button always active
            # Processing Logic
            try:
                taxes_list = [float(x.strip()) for x in impostos_input.split(",") if x.strip()]
            except:
                taxes_list = []

            result = utils.generate_fleet_json(
                data_hora=data_hora, numero_nota=numero_nota, chave_acesso=chave_acesso,
                cnpj_fornecedor=cnpj, nome_fantasia=d["nome_fantasia"], cidade_uf=d["cidade_uf"],
                valor_total=valor_total, taxes_found=taxes_list, tipo_combustivel=tipo_combustivel,
                placa=placa, motorista=motorista, km_atual=km_atual, km_anterior=km_anterior_db
            )

            col_res1, col_res2 = st.columns([2, 1])
            with col_res1:
                st.success("Transação Registrada na Blockchain Privada (Simulação)")

                # INTEGRATION: Append to Dashboard History
                val = result["status_validacao"]
                if val["km_consistente"] and not val["alerta"]:

                    # Estimate price for liters calculation (Demo consistency)
                    price_map = {"Gasolina": 5.89, "Etanol": 4.59, "Diesel": 6.10}
                    price = price_map.get(tipo_combustivel, 5.00)

                    # Defensively calculate
                    try:
                        litros_calc = valor_total / price
                    except:
                        litros_calc = 0

                    new_record = {
                        "data": pd.to_datetime(data_hora),
                        "placa": placa,
                        "valor_total": valor_total,
                        "litros": litros_calc,
                        "km_percorrido": km_atual - km_anterior_db,
                        "combustivel": tipo_combustivel,
                        "fornecedor": d["nome_fantasia"]
                    }

                    # Add to session state
                    st.session_state.df_history = pd.concat([
                        pd.DataFrame([new_record]),
                        st.session_state.df_history
                    ], ignore_index=True)

                    st.toast("Dashboard Atualizado com Sucesso! 📈", icon="🚀")
                with st.expander("Ver JSON de Registro"):
                    st.json(result, expanded=False)
            with col_res2:
                val = result["status_validacao"]
                if val["km_consistente"] and not val["alerta"]:
                    st.image(
                        "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Check_green_icon.svg/1200px-Check_green_icon.svg.png",
                        width=50)
                    st.markdown("**Auditado**")
                else:
                    st.error("Risco de Fraude")
                    if val["alerta"]: st.warning(val["alerta"])
# --- MODULE 2: ANALYTICS DASHBOARD ---
elif app_mode == "Business Intelligence":

    # 0. Data Setup
    df = st.session_state.df_history
    chart_template = "plotly_white"

    # Custom CSS for dashboard
    st.markdown("""
        <style>
        .metric-card {
            background-color: #f8f9fa;
            border-left: 5px solid #4e73df;
            padding: 15px;
            border-radius: 5px;
            color: #5a5c69;
        }
        </style>
    """, unsafe_allow_html=True)
    # 1. KPIs Section (Top Level)
    st.markdown("### 📊 Visão Geral da Frota")
    with st.container(border=True):
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Custo Total (30d)", f"R$ {df['valor_total'].sum():,.2f}")
        k2.metric("Volume Total", f"{df['litros'].sum():,.0f} L")
        k3.metric("Ticket Médio", f"R$ {df['valor_total'].mean():,.2f}")
        try:
            top_consumer = df.groupby("placa")["valor_total"].sum().idxmax()
        except:
            top_consumer = "N/A"
        k4.metric("Maior Consumidor", top_consumer)
    # 2. Temporal Analysis (Full Width - Trend is King)
    st.markdown("### 📈 Evolução de Gastos")
    with st.container(border=True):
        # Filter Logic
        top_vehicles = df.groupby("placa")["valor_total"].sum().nlargest(5).index.tolist()
        sel_vehicles = st.multiselect("Comparar Veículos", df["placa"].unique(), default=top_vehicles)

        # Chart Logic
        df["date_only"] = pd.to_datetime(df["data"]).dt.date
        df_filtered = df[df["placa"].isin(sel_vehicles)]

        if not df_filtered.empty:
            df_daily_veh = df_filtered.groupby(["date_only", "placa"])["valor_total"].sum().reset_index()
            fig_evo = px.line(df_daily_veh, x="date_only", y="valor_total", color="placa",
                              markers=True, template=chart_template, height=350)
            fig_evo.update_layout(xaxis_title=None, yaxis_title="R$ Gasto", legend_title=None,
                                  margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fig_evo, use_container_width=True)
        else:
            st.info("Selecione veículos para visualizar a tendência.")
    # 3. Categorical Breakdown (Side-by-Side)
    col_break_1, col_break_2 = st.columns(2)

    with col_break_1:
        with st.container(border=True):
            st.subheader("🏆 Ranking de Custo")
            df_rank = df.groupby("placa")["valor_total"].sum().reset_index().sort_values("valor_total",
                                                                                         ascending=False).head(5)
            fig_rank = px.bar(df_rank, x="placa", y="valor_total", text="valor_total", color="valor_total",
                              color_continuous_scale="Blues", template=chart_template)
            fig_rank.update_traces(texttemplate='R$ %{text:.2s}', textposition='outside')
            fig_rank.update_layout(xaxis_title=None, yaxis_title=None, showlegend=False, margin=dict(t=30))
            st.plotly_chart(fig_rank, use_container_width=True)
    with col_break_2:
        with st.container(border=True):
            st.subheader("⛽ Mix de Combustível")
            fig_pie = px.pie(df, names="combustivel", values="valor_total", hole=0.5, template=chart_template)
            fig_pie.update_traces(textposition='inside', textinfo='percent+label')
            fig_pie.update_layout(showlegend=False, margin=dict(t=30, b=10))
            st.plotly_chart(fig_pie, use_container_width=True)
    # 3.1 Efficiency Section (Restored)
    st.markdown("### ⚡ Eficiência Energética (KM/L)")
    with st.container(border=True):
        # Calculate Efficiency
        df_eff = df.groupby("placa")[["km_percorrido", "litros"]].sum().reset_index()
        df_eff = df_eff[df_eff["litros"] > 0]  # Avoid div by zero
        df_eff["kml"] = df_eff["km_percorrido"] / df_eff["litros"]
        df_eff = df_eff.sort_values("kml", ascending=False)

        fig_eff = px.bar(df_eff, x="placa", y="kml", color="kml", text="kml",
                         color_continuous_scale="Greens", template=chart_template)
        fig_eff.update_traces(texttemplate='%{text:.1f} km/l', textposition='outside')
        fig_eff.update_layout(xaxis_title=None, yaxis_title="KM/L", showlegend=False, margin=dict(t=30))

        # Add average line if data exists
        if not df_eff.empty:
            avg_kml = df_eff["kml"].mean()
            fig_eff.add_hline(y=avg_kml, line_dash="dot", annotation_text=f"Média: {avg_kml:.1f}",
                              annotation_position="bottom right")

        st.plotly_chart(fig_eff, use_container_width=True)
    # 4. Detailed Transaction Log (Bottom - The "Check" Layer)
    st.markdown("### 📋 Últimas Transações Registradas")
    with st.container(border=True):
        st.dataframe(
            df.sort_values("data", ascending=False).head(50),
            column_order=["data", "placa", "motorista", "valor_total", "litros", "combustivel", "fornecedor"],
            column_config={
                "data": st.column_config.DatetimeColumn("Data", format="DD/MM/YYYY HH:mm"),
                "valor_total": st.column_config.NumberColumn("Valor (R$)", format="R$ %.2f"),
                "litros": st.column_config.NumberColumn("Litros", format="%.1f L"),
            },
            use_container_width=True,
            hide_index=True,
            height=300
        )

