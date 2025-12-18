import streamlit as st
import pandas as pd
from datetime import datetime
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Gasoterapia HMWP", page_icon="🏥", layout="centered")

# --- CABEÇALHO COM IMAGEM LOCAL ---
def renderizar_cabecalho():
    col_logo, col_texto = st.columns([1, 5])

    with col_logo:
        # Busca o arquivo 'brasao.png' na pasta local
        try:
            st.image("brasao.png", width=80)
        except:
            # Se esquecer de colocar a imagem, avisa sutilmente
            st.warning("⚠️ Logo não encontrado")

    with col_texto:
        st.markdown("""
        <div style='vertical-align: middle;'>
            <h5 style='margin-bottom: 0px; color: #555;'>Prefeitura do Município de São Paulo</h5>
            <h3 style='margin-top: 0px; color: #000;'>Hospital Municipal Prof. Waldomiro de Paula</h3>
            <p style='font-size: 14px; color: gray;'><i>Serviço de Gasoterapia e Engenharia Clínica</i></p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()

# Exibe o cabeçalho no topo de todas as telas
renderizar_cabecalho()

# --- LISTA DE TÉCNICOS ---
LISTA_TECNICOS = [
    "Selecione seu nome...",
    "Alcindo Ferreira Santana",
    "Alex de Souza Andrade",
    "Alessandro Alves do Nascimento",
    "Bruno Signorelli",
    "Ed Carlos de Castro",
    "Endreo Lima Borges",
    "Juliano Pereira Rodrigues",
    "Maurilio Martins dos Santos",
    "Natália Nazareth Gomes Ramos",
    "Ricardo Andrade Neto",
    "Wagner Rogério Souza de Oliveira"
]

# --- GESTÃO DE MEMÓRIA ---
if 'pagina_atual' not in st.session_state:
    st.session_state['pagina_atual'] = 'menu'
if 'parametro_atual' not in st.session_state:
    st.session_state['parametro_atual'] = None

# --- CONEXÃO COM GOOGLE SHEETS (HÍBRIDA) ---
def conectar_google_sheets():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    
    try:
        # Tenta conectar via Nuvem (Secrets do Streamlit Cloud)
        creds_dict = dict(st.secrets["gcp_service_account"])
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
        client = gspread.authorize(creds)
        sheet = client.open("Gasoterapia_DB")
        return sheet
        
    except Exception:
        # Tenta conectar via Arquivo Local (PC)
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
            client = gspread.authorize(creds)
            sheet = client.open("Gasoterapia_DB") 
            return sheet
        except Exception as e:
            st.error("⚠️ Erro de Conexão: Não foi possível conectar ao Google Sheets.")
            return None

# --- FUNÇÃO: SALVAR DADOS ---
def salvar_no_google_sheets(aba_nome, dados_dict):
    st.info(f"🔄 Salvando dados em '{aba_nome}'...")
    
    sheet = conectar_google_sheets()
    
    if sheet:
        try:
            worksheet = sheet.worksheet(aba_nome)
            cabecalhos = worksheet.row_values(1)
            
            if not cabecalhos:
                st.error("❌ ERRO: Planilha sem cabeçalhos.")
                return

            linha_para_salvar = [""] * len(cabecalhos)
            dados_encontrados = 0
            
            for coluna_nome, valor in dados_dict.items():
                coluna_limpa = coluna_nome.strip()
                index = -1
                for i, cabecalho in enumerate(cabecalhos):
                    if cabecalho.strip().lower() == coluna_limpa.lower():
                        index = i
                        break
                
                if index != -1:
                    linha_para_salvar[index] = str(valor)
                    dados_encontrados += 1
            
            if dados_encontrados == 0:
                st.error("❌ ERRO: Nenhuma coluna coincidiu. Verifique a planilha.")
                return
            
            worksheet.append_row(linha_para_salvar)
            
            tecnico = dados_dict.get('Nome do Técnico', 'Técnico')
            st.success(f"✅ SUCESSO! Leitura registrada por {tecnico}.")
            st.balloons()
            
        except Exception as e:
            st.error(f"❌ Erro ao salvar: {e}")

# --- MÓDULO 1: TANQUES E CENTRAIS ---
def form_equipamento(tipo_gas):
    if st.button("⬅️ Voltar ao Menu"):
        st.session_state['pagina_atual'] = 'menu'
        st.rerun()

    mapa_gas = {
        "oxigenio": {"nome": "Oxigênio Líquido (O2)", "cor": "blue", "icon": "🔵"},
        "nitrogenio": {"nome": "Nitrogênio (N2)", "cor": "gray", "icon": "⚫"},
        "oxido_nitroso": {"nome": "Central Óxido Nitroso (N2O)", "cor": "blue", "icon": "🔵"}
    }
    
    info = mapa_gas.get(tipo_gas, {"nome": tipo_gas.upper(), "cor": "black", "icon": "❓"})
    st.markdown(f"<h3 style='color:{info['cor']}'>{info['icon']} {info['nome']}</h3>", unsafe_allow_html=True)

    with st.form(key=f"form_{tipo_gas}"):
        st.write("#### Identificação")
        tecnico = st.selectbox("Técnico Responsável", LISTA_TECNICOS, key="tec_tanque")
        st.divider()

        if tipo_gas == "oxido_nitroso":
            st.write("### Controle de Baterias")
            c1, c2 = st.columns(2)
            with c1:
                kilos_a = st.number_input("Kilos (A)", min_value=0.0, step=1.0, key="n2o_ka")
                uso_a = st.selectbox("Em Uso? (A)", ["Não", "Sim"], key="n2o_ua")
            with c2:
                kilos_b = st.number_input("Kilos (B)", min_value=0.0, step=1.0, key="n2o_kb")
                uso_b = st.selectbox("Em Uso? (B)", ["Não", "Sim"], key="n2o_ub")
            
            dados = {
                "Data": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "Nome do Técnico": tecnico,
                "Equipamento": "Óxido Nitroso",
                "Kilos A": kilos_a, "Em Uso A": uso_a, "Kilos B": kilos_b, "Em Uso B": uso_b
            }
        else:
            col1, col2 = st.columns(2)
            with col1: polegadas = st.number_input("Nível (Polegadas)", min_value=0.0, step=0.1)
            with col2: pressao = st.number_input("Pressão (bar/psi)", min_value=0.0, step=0.1)
            
            plantao = "Geral"
            if tipo_gas == "oxigenio": plantao = st.selectbox("Plantão", ["DIURNO", "NOTURNO"])

            dados = {
                "Data": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "Nome do Técnico": tecnico,
                "Equipamento": info['nome'],
                "Plantão": plantao, "Polegadas": polegadas, "Pressão": pressao
            }

        obs = st.text_area("Observações")
        dados["Obs"] = obs
        
        submit = st.form_submit_button(f"Salvar Leitura")

    if submit:
        if tecnico == "Selecione seu nome...":
            st.warning("⚠️ Por favor, selecione seu nome antes de salvar.")
        else:
            salvar_no_google_sheets("Tanques", dados)

# --- MÓDULO 2: RONDA POR ANDARES ---
def form_ronda(andar):
    if st.button("⬅️ Voltar ao Menu"):
        st.session_state['pagina_atual'] = 'menu'
        st.rerun()

    mapa_andares = { "0": "Térreo", "1": "1º Andar", "2": "2º Andar", "3": "3º Andar" }
    nome_andar = mapa_andares.get(andar, f"{andar}º Andar")
    st.subheader(f"📋 Ronda: {nome_andar}")
    
    setores_por_andar = {
        "0": [ "T1 - Cil 7735", "Corredor - Cil 7740", "T2 - Cil 7703", "T2 - Cil 7739",
            "T3 - Cil 7746", "Choque - Cil 7723", "Choque - Cil 7722", "PSI - Cil 7748",
            "Sala 8 - Cil 7728", "Tomo - Cil 7720", "T4 - Cil 7730", "T5 - Cil 7732", "T5 - Cil 7731" ],
        "1": [ "Cilindro 7724", "Cilindro 7718", "Cilindro 7714", "Cilindro 7717", 
            "Cilindro 7742", "Cilindro 7743", "Cilindro 7747", "Cilindro 7741", "Cilindro 7737" ],
        "2": [ "Cilindro 7712", "Cilindro 7713", "Cilindro 7749" ],
        "3": [ "Cilindro 7721", "Cilindro 7733", "Cilindro 7716", "Cilindro 7711",
            "Cilindro 7726", "Cilindro 7727", "Cilindro 7744", "Cilindro 7707" ]
    }
    
    lista_itens = setores_por_andar.get(andar, [])

    with st.form(key=f"form_ronda_{andar}"):
        st.write("#### Identificação")
        tecnico = st.selectbox("Técnico Responsável", LISTA_TECNICOS, key="tec_ronda")
        st.divider()

        dados_coletados = {}
        for item in lista_itens:
            dados_coletados[item] = st.text_input(f"{item}", placeholder="Status")
        
        st.divider()
        obs_geral = st.text_area("Observações Gerais")
        
        submit_ronda = st.form_submit_button(f"Finalizar Ronda")
        
    if submit_ronda:
        if tecnico == "Selecione seu nome...":
            st.warning("⚠️ Por favor, selecione seu nome antes de salvar.")
        else:
            dados_finais = {
                "Data": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "Nome do Técnico": tecnico,
                "Andar": nome_andar,
                "Observacoes": obs_geral
            }
            dados_finais.update(dados_coletados)
            salvar_no_google_sheets("Ronda_Cilindros", dados_finais)

# --- ROTEADOR ---
try: params = st.query_params
except: params = {}
modo_qr = params.get("form", None)

if modo_qr:
    if modo_qr == "tanque":
        gas = params.get("gas", "oxigenio")
        if isinstance(gas, list): gas = gas[0]
        form_equipamento(gas)
    elif modo_qr == "ronda":
        andar = params.get("andar", "0")
        if isinstance(andar, list): andar = andar[0]
        form_ronda(andar)
else:
    if st.session_state['pagina_atual'] == 'menu':
        st.title("Central de Gás")
        st.info("Modo Manual (Sem QR Code)")
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("### 📦 Tanques")
            if st.button("Tanque Oxigênio"): 
                st.session_state['pagina_atual'] = 'tanque'; st.session_state['parametro_atual'] = 'oxigenio'; st.rerun()
            if st.button("Tanque Nitrogênio"): 
                st.session_state['pagina_atual'] = 'tanque'; st.session_state['parametro_atual'] = 'nitrogenio'; st.rerun()
            if st.button("Central N2O"): 
                st.session_state['pagina_atual'] = 'tanque'; st.session_state['parametro_atual'] = 'oxido_nitroso'; st.rerun()
        with col_b:
            st.markdown("### 📋 Ronda Andares")
            if st.button("Ronda Térreo"): 
                st.session_state['pagina_atual'] = 'ronda'; st.session_state['parametro_atual'] = '0'; st.rerun()
            if st.button("Ronda 1º Andar"): 
                st.session_state['pagina_atual'] = 'ronda'; st.session_state['parametro_atual'] = '1'; st.rerun()
            if st.button("Ronda 2º Andar"): 
                st.session_state['pagina_atual'] = 'ronda'; st.session_state['parametro_atual'] = '2'; st.rerun()
            if st.button("Ronda 3º Andar"): 
                st.session_state['pagina_atual'] = 'ronda'; st.session_state['parametro_atual'] = '3'; st.rerun()

    elif st.session_state['pagina_atual'] == 'tanque':
        form_equipamento(st.session_state['parametro_atual'])
    elif st.session_state['pagina_atual'] == 'ronda':
        form_ronda(st.session_state['parametro_atual'])