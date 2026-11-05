import streamlit as st
import pandas as pd
from fpdf import FPDF
import datetime
from PIL import Image
import io
import os

# 1. Configuração da página
st.set_page_config(page_title="Radar de Expansão", layout="centered")

# --- SISTEMA DE LOGIN ---
TIMES_AUTORIZADOS = {
    "Expansão": {
        "Pablo": "55997260245",
        "Lucas": "257030",
        "Eduardo": "5499865084",
        "Eduardo Pedroso": "1702",
        "Estevam": "5496964416",    
        "Laércio": "5492130467",
        "Rocha": "4491332648",
        "Juliano": "5481345155",
        "Gabriel": "54997114483",
        "Luan": "5496001432",
        "Naudal": "5181285090",
    },
    "Time Cintia": {
        "Cintia": "5491455202",
        "Juliano Petrarca": "5491092683",
        "Fais Abdalla": "5497059493",
        "Tiago Machado": "5496756992",
        "Rodrigo Ferreira": "5491145900",
    },
    "Time Laerti": {
        "Laerti": "5492371861",
        "Andre Jaime": "5491828716",
        "Larissa dos Santos": "5491828716",
        "Luiz Kuhn": "5492086338",
        "Fabio Baldasso": "5491454817",
        "Cleiton de Lima": "5492092524",
    }, 
    "Brair Imóveis": {
        "Ricardo": "5499367651",
        "Lucas Schwingel": "5499096535",
        "Marina": "5496141432",
    }
}

if 'logado' not in st.session_state:
    st.session_state.logado = False

def tela_login():
    st.markdown("""
        <style>
        .login-box {
            padding: 2.5rem;
            border-radius: 10px;
            border: 1px solid #4a5568;
            background-color: rgba(157, 165, 177, 0.1);
            margin-top: 50px;
        }
        </style>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="login-box">', unsafe_allow_html=True)
        st.title("🔐 Acesso Restrito")
        st.subheader("Radar de Expansão")
        
        nome_input = st.text_input("Nome Completo")
        celular_input = st.text_input("Número de Celular (com DDD)", placeholder="Ex: 519XXXXXXXX")
        
        if st.button("ENTRAR"):
            usuario_encontrado = False
            # Busca em todos os times sem precisar selecionar
            for time_nome, usuarios in TIMES_AUTORIZADOS.items():
                if nome_input in usuarios and usuarios[nome_input] == celular_input:
                    st.session_state.logado = True
                    st.session_state.usuario_nome = nome_input
                    st.session_state.usuario_time = time_nome
                    usuario_encontrado = True
                    break
            
            if usuario_encontrado:
                st.rerun()
            else:
                st.error("Usuário não cadastrado ou dados incorretos.")
        st.markdown('</div>', unsafe_allow_html=True)

if not st.session_state.logado:
    tela_login()
else:
    # Barra Lateral
    st.sidebar.write(f"👥 Time: **{st.session_state.usuario_time}**")
    st.sidebar.write(f"👤 Usuário: **{st.session_state.usuario_nome}**")
    if st.sidebar.button("Sair"):
        st.session_state.logado = False
        st.rerun()

    # --- ESTILIZAÇÃO UI STREAMLIT ---
    st.markdown("""
        <style>
        [data-testid="stMetricValue"] { font-size: 1.6rem !important; }
        [data-testid="stMetricLabel"] { font-size: 0.9rem !important; }
        .stSelectSlider label { font-size: 0.85rem !important; font-weight: bold; }
        .score-container {
            background-color: rgba(157, 165, 177, 0.1);
            padding: 1.5rem;
            border-radius: 10px;
            border: 1px solid #4a5568;
            text-align: center;
            margin-bottom: 1rem;
        }
        .sub-score-text { font-size: 1.1rem; margin: 5px 0; }
        .total-score-text { font-size: 3.5rem; font-weight: bold; margin-top: -10px; }
        .classificacao-text { font-size: 1.4rem; font-weight: bold; margin-top: 10px; text-transform: uppercase; }
        .recomendacao-text { font-size: 0.95rem; margin-bottom: 15px; font-style: italic; line-height: 1.2; }
        </style>
        """, unsafe_allow_html=True)

    def formatar_br(valor, casas=2):
        try:
            if pd.isna(valor): return "0"
            return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
        except: return str(valor)

    def exportar_pdf(dados_cidade, endereco, obs, avaliacoes, concorrencia, polos, caracteristicas, foto_arquivo, perc_final, score_mercado, score_ponto, p_merc_txt, p_ponto_txt):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_margins(10, 10, 10)
        
        def clean(txt):
            if txt is None: return ""
            t = str(txt).replace('\u2013', '-').replace('\u2014', '-').replace('\u2022', '*')
            return t.encode('windows-1252', 'replace').decode('windows-1252')

        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 6, txt=clean("Relatorio de Expansao - Analise de Ponto"), ln=True, align='C')
        
        # --- INFORMAÇÕES DE USUÁRIO E TIME ADICIONADAS AQUI ---
        usuario_logado = st.session_state.get('usuario_nome', 'N/A')
        time_logado = st.session_state.get('usuario_time', 'N/A')
        pdf.set_font("Arial", "", 8)
        pdf.cell(0, 4, txt=clean(f"Avaliador: {usuario_logado} | Equipe: {time_logado}"), ln=True, align='C')
        pdf.ln(2)
        # ---------------------------------------------------
        
        pdf.set_fill_color(30, 33, 48)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 8, txt=clean(f"ADERENCIA TOTAL: {perc_final}"), ln=True, align='C', fill=True)
        
        pdf.set_fill_color(240, 240, 240)
        pdf.set_text_color(50, 50, 50)
        pdf.cell(0, 6, txt=clean(f"Mercado da Cidade: {p_merc_txt}  |  Dados do Ponto: {p_ponto_txt}"), ln=True, align='C', fill=True)
        
        pdf.set_text_color(0, 0, 0)
        pdf.ln(4)

        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 5, txt=clean("1. DADOS DO MERCADO"), ln=True)
        pdf.set_font("Arial", "", 9)
        pdf.cell(0, 5, txt=clean(f"Cidade: {dados_cidade.get('Município', 'N/A')} - {dados_cidade.get('UF', '')}"), ln=True)
        
        pdf.set_font("Arial", "B", 8)
        col_w = 63
        pdf.cell(col_w, 5, txt=clean(f"Populacao: {formatar_br(dados_cidade.get('População', 0), 0)}"), ln=0)
        pdf.cell(col_w, 5, txt=clean(f"Lojas Atuais: {formatar_br(dados_cidade.get('N° FSJ', 0), 0)}"), ln=0)
        pdf.cell(col_w, 5, txt=clean(f"Renda Media: {formatar_br(dados_cidade.get('Renda Média Domiciliar (SM)', 0), 2)}"), ln=1)
        pdf.cell(col_w, 5, txt=clean(f"Share: {formatar_br(dados_cidade.get('%Share', 0) * 100, 2)}%"), ln=0)
        pdf.cell(col_w, 5, txt=clean(f"Demanda: {formatar_br(dados_cidade.get('Demanda', 0), 2)}"), ln=0)
        pdf.cell(col_w, 5, txt=clean(f"Lojas Cabem: {formatar_br(dados_cidade.get('Lojas Cabem', 0), 0)}"), ln=1)
        
        pdf.ln(4)

        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 5, txt=clean("2. LOCALIZACAO"), ln=True)
        pdf.set_font("Arial", "", 8)
        pdf.multi_cell(0, 4, txt=clean(f"Endereco: {endereco}"))
        
        pdf.ln(4)

        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 5, txt=clean("3. ANALISE TECNICA DO PONTO"), ln=True)
        pdf.ln(2)
        
        y_topo_tecnico = pdf.get_y()
        pdf.set_font("Arial", "B", 8)
        pdf.cell(60, 5, txt=clean("FLUXOS E CONCORRENCIA"), ln=True)
        pdf.set_font("Arial", "", 8)
        for k, v in avaliacoes.items():
            pdf.cell(60, 4, txt=clean(f"- {k}: {v}"), ln=True)
        for k, v in concorrencia.items():
            pdf.cell(60, 4, txt=clean(f"- {k}: {v}"), ln=True)
        y_final_col1 = pdf.get_y()

        pdf.set_y(y_topo_tecnico)
        pdf.set_x(75)
        pdf.set_font("Arial", "B", 8)
        pdf.cell(60, 5, txt=clean("CARACTERISTICAS E POLOS"), ln=True)
        pdf.set_font("Arial", "", 8)
        for k, v in caracteristicas.items():
            pdf.set_x(75)
            pdf.cell(60, 4, txt=clean(f"- {k}: {v}"), ln=True)
        y_final_col2 = pdf.get_y()

        pdf.set_y(y_topo_tecnico)
        pdf.set_x(140)
        pdf.set_font("Arial", "B", 8)
        pdf.cell(60, 5, txt=clean("OBSERVACOES DA VISTORIA:"), ln=True)
        pdf.set_font("Arial", "", 8)
        pdf.set_x(140)
        pdf.multi_cell(60, 4, txt=clean(obs))
        y_final_col3 = pdf.get_y()

        y_apos_tecnico = max(y_final_col1, y_final_col2, y_final_col3)
        pdf.set_y(y_apos_tecnico + 8)
        pdf.set_font("Arial", "B", 10)
        pdf.cell(0, 5, txt=clean("4. FOTO DO PONTO"), ln=True)
        pdf.ln(4) 

        if foto_arquivo:
            try:
                img = Image.open(foto_arquivo)
                if img.mode in ("RGBA", "P"): img = img.convert("RGB")
                largura_disponivel = 190 
                altura_disponivel = 280 - pdf.get_y() - 10 
                w_orig, h_orig = img.size
                proporcao = h_orig / w_orig
                largura_final = largura_disponivel
                altura_final = largura_final * proporcao
                if altura_final > altura_disponivel:
                    altura_final = altura_disponivel
                    largura_final = altura_final / proporcao
                img_path = "temp_pdf_foto.jpg"
                img.save(img_path, quality=85)
                pdf.image(img_path, x=10, y=pdf.get_y(), w=largura_final)
                os.remove(img_path)
            except: pass
            
        return pdf.output(dest='S').encode('latin-1', errors='replace')

    @st.cache_data
    def load_data():
        try:
            file_path = 'Ranking PCA.xlsx'
            if not os.path.exists(file_path): return None
            df_raw = pd.read_excel(file_path, header=None)
            header_idx = 0
            for i, row in df_raw.iterrows():
                if "Município" in [str(val).strip() for val in row.values]:
                    header_idx = i
                    break
            df = pd.read_excel(file_path, skiprows=header_idx)
            df.columns = [str(c).strip() for c in df.columns]
            return df
        except: return None

    df = load_data()

    if df is not None:
        st.title("🎯 Radar de Expansão")
        st.subheader("1. Mercado da Cidade")
        cidades = sorted(df['Município'].dropna().unique())
        col_cidade, col_uf = st.columns([4, 1])
        
        with col_cidade:
            cidade_selecionada = st.selectbox("Selecione o município:", options=cidades, index=None, placeholder="Escolha uma cidade...")
        
        if cidade_selecionada:
            dados = df[df['Município'] == cidade_selecionada].iloc[0]
            estado_cidade = dados.get('UF', '')
            with col_uf: st.text_input("Estado:", value=estado_cidade, disabled=True)
            
            populacao_cidade = dados.get('População', 0)
            lojas_atuais = dados.get('N° FSJ', 0)
            lojas_cabem_valor = dados.get('Lojas Cabem', 0)
            share_valor_original = dados.get('%Share', 0)
            demanda_cidade = dados.get('Demanda', 0)
            renda_media = dados.get('Renda Média Domiciliar (SM)', 0)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("👥 População", formatar_br(populacao_cidade, 0))
                st.metric("📊 Share", f"{formatar_br(share_valor_original * 100, 2)}%")
            with col2:
                st.metric("🏠 Lojas Atuais", formatar_br(lojas_atuais, 0))
                st.metric("📈 Demanda", formatar_br(demanda_cidade, 2))
            with col3:
                st.metric("💰 Renda Média", formatar_br(renda_media, 2))
                st.metric("🏗️ Lojas Cabem", formatar_br(lojas_cabem_valor, 0))

            score_mercado = 0
            if lojas_cabem_valor > 0: score_mercado += 15
            if share_valor_original <= 0.30: score_mercado += 15
            
            if estado_cidade == "RS":
                if demanda_cidade < 1200000: score_mercado -= 15
                if populacao_cidade < 6000: score_mercado -= 15
                bonus = 0
                if populacao_cidade > 6000: bonus += 4.5
                if demanda_cidade > 1200000: bonus += 4.5
                score_mercado += bonus
            elif estado_cidade in ["SC", "PR"]:
                if demanda_cidade < 2000000: score_mercado -= 15 
                if populacao_cidade < 15000: score_mercado -= 15 
                bonus = 0
                if populacao_cidade > 15000: bonus += 4.5
                if demanda_cidade > 2000000: bonus += 4.5
                score_mercado += bonus
            
            score_mercado = max(0, min(30, score_mercado))

            st.markdown("---")
            st.subheader("2. Mídia e Localização")
            endereco = st.text_input("📍 Link ou Endereço do Ponto:")
            foto = st.file_uploader("📸 Foto do Imóvel:", type=['jpg', 'jpeg', 'png'])
            
            st.markdown("---")
            st.subheader("3. Dados do Ponto")
            opcoes_padrao = ["Selecionar", "Baixo", "Médio", "Alto"]
            opcoes_renda = ["Selecionar", "Baixa", "Média", "Alta"]
            opcoes_boa_ruim = ["Selecionar", "Boa", "Ruim"]
            opcoes_posicao = ["Selecionar", "Esquina +", "Esquina -", "Meio de quadra > 20m", "Meio de quadra < 20m", "Rótula"]
            opcoes_vagas_novas = ["Selecionar", ">10", "6 á 10", "1 á 5", "Não"]

            peso_fluxo_pessoas = {"Selecionar": 0, "Baixo": 5, "Médio": 10, "Alto": 15}
            peso_padrao = {"Selecionar": 0, "Baixo": 1, "Médio": 3, "Alto": 5}
            peso_renda = {"Selecionar": 0, "Baixa": 1, "Média": 5, "Alta": 3}
            peso_concorrencia = {"Selecionar": 0, "Baixo": 5, "Médio": 2, "Alto": -5} 
            peso_canibalizacao = {"Selecionar": 0, "Baixo": -2, "Médio": -6, "Alto": -10}
            
            col_a, col_b = st.columns(2); col_c, col_d = st.columns(2)
            with col_a: f_pess = st.select_slider("Fluxo de pessoas", options=opcoes_padrao, value="Selecionar")
            with col_b: f_veic = st.select_slider("Fluxo de veículos", options=opcoes_padrao, value="Selecionar")
            with col_c: c_rend = st.select_slider("Classificação de renda", options=opcoes_renda, value="Selecionar")
            with col_d: c_popu = st.select_slider("Concentração populacional", options=opcoes_padrao, value="Selecionar")

            st.markdown("<h3 style='text-align: center;'>Características do Ponto</h3>", unsafe_allow_html=True)
            cp1, cp2, cp3 = st.columns(3)
            with cp1: char_local = st.selectbox("Local", options=["Selecionar", "Centro", "Bairro", "Interligação", "Intrabairro"])
            with cp2: char_posicao = st.selectbox("Posição", options=opcoes_posicao)
            with cp3: char_visib = st.selectbox("Visibilidade", options=opcoes_boa_ruim)
            
            cp4, cp5, cp6 = st.columns(3)
            with cp4: char_acess = st.selectbox("Acessibilidade", options=opcoes_boa_ruim)
            with cp5: char_vagas = st.selectbox("Vagas", options=opcoes_vagas_novas)
            with cp6: char_solar = st.selectbox("Posição Solar", options=opcoes_boa_ruim)

            st.markdown("<h3 style='text-align: center;'>Concorrência</h3>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1: conc_redes = st.select_slider("Redes", options=opcoes_padrao, value="Selecionar")
            with c2: conc_indep = st.select_slider("Independentes", options=opcoes_padrao, value="Selecionar")
            with c3: conc_canib = st.select_slider("Canibalização", options=opcoes_padrao, value="Selecionar")

            st.markdown("<h3 style='text-align: center;'>Polos geradores de tráfego</h3>", unsafe_allow_html=True)
            p1, p2, p3 = st.columns(3)
            with p1: polo_super = st.checkbox("Supermercado")
            with p2: polo_pada = st.checkbox("Padaria")
            with p3: polo_hosp = st.checkbox("Hospital/UPA")
            p4, p5, p6 = st.columns(3)
            with p4: polo_banc = st.checkbox("Bancos/Lotéricas")
            with p5: polo_pet = st.checkbox("PetShop")
            with p6: polo_fem = st.checkbox("Lojas público feminino")

            observacoes = st.text_area("📝 Observações da Vistoria:", height=80)

            score_ponto_calc = peso_fluxo_pessoas[f_pess] + peso_padrao[f_veic] + peso_renda[c_rend] + peso_padrao[c_popu]
            score_ponto_calc += peso_concorrencia[conc_redes] + peso_concorrencia[conc_indep] + peso_canibalizacao[conc_canib]
            score_ponto_calc += (5 if polo_super else 0) + (4 if polo_pada else 0) + (3 if polo_hosp else 0)
            score_ponto_calc += (3 if polo_banc else 0) + (2 if polo_pet else 0) + (3 if polo_fem else 0)
            
            if char_posicao == "Esquina +": 
                score_ponto_calc += 7
            elif char_posicao == "Esquina -": 
                score_ponto_calc += 5
            elif char_posicao == "Rótula": 
                score_ponto_calc += 4
            elif char_posicao == "Meio de quadra < 20m":
                if estado_cidade == "SC": score_ponto_calc -= 5
                elif estado_cidade == "PR": score_ponto_calc -= 3
                elif estado_cidade == "RS": score_ponto_calc -= 2
            elif char_posicao == "Meio de quadra > 20m":
                if estado_cidade == "SC": score_ponto_calc -= 3
                elif estado_cidade == "PR": score_ponto_calc -= 2
                elif estado_cidade == "RS": score_ponto_calc += 1

            if char_vagas == ">10": score_ponto_calc += 5
            elif char_vagas == "6 á 10": score_ponto_calc += 3
            elif char_vagas == "1 á 5": score_ponto_calc += 1
            elif char_vagas == "Não": score_ponto_calc -= 5

            if char_acess == "Boa": score_ponto_calc += 3
            elif char_acess == "Ruim": score_ponto_calc -= 5
            if char_visib == "Boa": score_ponto_calc += 3
            elif char_visib == "Ruim": score_ponto_calc -= 3
            if char_solar == "Boa": score_ponto_calc += 2

            score_ponto = max(0, min(70, score_ponto_calc))
            porcentagem_final = score_mercado + score_ponto

            if porcentagem_final > 90: label_class, txt_recomenda, cor_destaque = "Premium", "Ponto de altíssima prioridade; solicitar estudo.", "#00ffcc"
            elif porcentagem_final >= 70: label_class, txt_recomenda, cor_destaque = "Favorável", "Ponto sólido; ajustes menores em negociação de aluguel.", "#f1c40f"
            elif porcentagem_final >= 60: label_class, txt_recomenda, cor_destaque = "Médio Risco", "Requer análise interna; olhar atento às características.", "#e67e22"
            else: label_class, txt_recomenda, cor_destaque = "Inviável", "Reprovado tecnicamente; alto risco de ROI negativo.", "#ff4b4b"

            if st.button("📊 AVALIAR"):
                p_merc_txt = f"{(score_mercado / 30) * 100:.2f}%"
                p_ponto_txt = f"{(score_ponto / 70) * 100:.2f}%"

                st.markdown(f"""
                    <div class="score-container">
                        <div class="sub-score-text">Mercado da Cidade: <b>{p_merc_txt}</b></div>
                        <div class="sub-score-text">Dados do Ponto: <b>{p_ponto_txt}</b></div>
                        <hr style="border: 0.5px solid #4a5568; margin: 20px 0;">
                        <div class="classificacao-text" style="color: {cor_destaque};">{label_class}</div>
                        <div class="total-score-text" style="color: {cor_destaque};">{porcentagem_final:.2f}%</div>
                        <div class="recomendacao-text">{txt_recomenda}</div>
                    </div>
                """, unsafe_allow_html=True)

                aval = {"Fluxo Pessoas": f_pess, "Fluxo Veiculos": f_veic, "Renda": c_rend, "Concentracao": c_popu}
                conc = {"Redes": conc_redes, "Independentes": conc_indep, "Canibalizacao": conc_canib}
                
                pol_ativos = []
                if polo_super: pol_ativos.append("Super")
                if polo_pada: pol_ativos.append("Padaria")
                if polo_hosp: pol_ativos.append("Hospital")
                if polo_banc: pol_ativos.append("Bancos")
                if polo_pet: pol_ativos.append("Pet")
                if polo_fem: pol_ativos.append("Lojas Fem")
                
                caract = {
                    "Local": char_local, 
                    "Posicao": char_posicao, 
                    "Visib": char_visib, 
                    "Acess": char_acess, 
                    "Vagas": char_vagas, 
                    "Sol": char_solar,
                    "Polos": ", ".join(pol_ativos) if pol_ativos else "Nenhum"
                }

                pdf_bytes = exportar_pdf(dados, endereco, observacoes, aval, conc, pol_ativos, caract, foto, f"{porcentagem_final:.2f}% ({label_class})", score_mercado, score_ponto, p_merc_txt, p_ponto_txt)
                st.download_button(label="🚀 Baixar Relatório PDF", data=pdf_bytes, file_name=f"Relatorio_{cidade_selecionada}.pdf", mime="application/pdf")
        else:
            st.info("Por favor, selecione um município.")
    else:
        st.error("Arquivo 'Ranking PCA.xlsx' não encontrado.")
