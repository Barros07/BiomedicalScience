#Importar as bibliotecas necessárias
#Definir a diretriz dos ficheiros e os nomes dos ficheiros
#Ler os ficheiros .txt
#Processar os dados para calcular a FFT e encontrar os máximos
#Gerar gráficos para visualização dos sinais e das FFTs
#Criar uma tabela com os resultados dos máximos das FFTs

import os
import numpy as np
import plotly.graph_objs as go
from plotly.subplots import make_subplots
from plotly import figure_factory as ff

pasta_trabalho = r"C:\Users\HP\Desktop\Trabalho_EG"

taxa_amostragem = 1000   

nomes_sinais = [
    "ChannelTyla",
    "Masterofpuppets",
    "MemóriaRosalia",
    "Piscarpes",
    "Possoatenaodarflores",
    "Repouso"
]


def ler_ficheiro_txt(caminho):
    return np.loadtxt(caminho)

resultado_fft = []

for nome in nomes_sinais:

    ficheiro_sinal = os.path.join(pasta_trabalho, f"{nome}.txt")
    ficheiro_fft = os.path.join(pasta_trabalho, f"FFT({nome}).txt")

    if not os.path.exists(ficheiro_sinal):
        print(f"[AVISO] Ficheiro não encontrado: {ficheiro_sinal}")
        continue

    # Tempo
    if nome.lower() == "repouso":
        limite_amostras = 20 * taxa_amostragem   # 20 segundos
    else:
        limite_amostras = 120 * taxa_amostragem  # 120 segundos

    sinal = ler_ficheiro_txt(ficheiro_sinal)[:limite_amostras]
    tempo = np.arange(len(sinal)) / taxa_amostragem
    usar_fft = os.path.exists(ficheiro_fft)

    if usar_fft:
        fft = ler_ficheiro_txt(ficheiro_fft)[:limite_amostras]


        N = len(fft)
        fft = fft[:N // 2]
        frequencias = np.linspace(0, taxa_amostragem / 2, len(fft))

        idx_max = np.argmax(fft)
        freq_max = frequencias[idx_max]
        amp_max = fft[idx_max]
        resultado_fft.append([nome, round(freq_max, 3), round(amp_max, 6)])

# Gráficos
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=("Sinal no Tempo", "FFT (Espectro de Frequência)")
    )

    fig.add_trace(go.Scatter(
        x=tempo, y=sinal,
        mode="lines", name="Sinal EEG"),
        row=1, col=1
    )

    if usar_fft:
        fig.add_trace(go.Scatter(
            x=frequencias, y=fft,
            mode="lines", name="FFT",
            line=dict(color="red")),
            row=2, col=1
        )

        
        fig.update_xaxes(range=[2, 25], row=2, col=1)

    fig.update_xaxes(title_text="Tempo (s)", row=1, col=1)
    fig.update_yaxes(title_text="Amplitude (uV)", row=1, col=1)

    if usar_fft:
        fig.update_xaxes(title_text="Frequência (Hz)", row=2, col=1)
        fig.update_yaxes(title_text="Amplitude FFT", row=2, col=1)

    fig.update_layout(
        height=900,
        width=1000,
        title_text=f"Análise EEG – {nome}"
    )

    fig.show()

#Tabela de resultados da FFT
fig_tabela = ff.create_table(
    [["Estímulo", "Freq. Máx (Hz)", "Amplitude Máx"]] + resultado_fft
)

fig_tabela.update_layout(width=700, height=300)
fig_tabela.show()
