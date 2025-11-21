#Importar as bibliotecas necessárias.
#Definição da diretriz onde estão guardados os ficheiros com os sinais ECG.
#Identificação dos ficheiros necessários para análise.
#Implementação de um filtro que elimina ruídos indesejados, ou seja, ruídos de baixa frequência (movimento) e alta frequência (interferência).
#Leitura do sinal e aplicação do filtro
#Deteção dos picos R através da função find_peaks da biblioteca SciPy.
#Cálculo dos intervalos RR e conversão para BPM
#Gerar Graficos e da tabela


import os                          # Permite manipular o sistema de ficheiros
import numpy as np                 # Biblioteca para operações numéricas
import pandas as pd               
import plotly.graph_objects as go  # Permite a representação grãfica
from scipy.signal import butter, filtfilt, find_peaks   # Filtros e deteção de picos


#Caminho para a pasta onde estão os ficheiros de ECG 
pasta = r"C:\Users\HP\Desktop\Trabalho_ECG"

ficheiros = {
    "Batimento_repouso": os.path.join(pasta, "Batimento em repouso.txt"),      
    "Batimento_exercicio": os.path.join(pasta, "Batimento em exercicio.txt"),  
    "repouso_total": os.path.join(pasta, "Tempo Total Repouso.txt"),           
    "exercicio_total": os.path.join(pasta, "Tempo Total Exercicio.txt")        
}


#Função que cria um filtro 
def filtro_passabanda(freq_baixa, freq_alta, fs, ordem=4):
    nyquist = 0.5 * fs                                
    baixa = freq_baixa / nyquist                      # Normalização
    alta = freq_alta / nyquist                        # Normalização
    b, a = butter(ordem, [baixa, alta], btype='band') 
    return b, a

#Função que aplica o filtro definido ao sinal 
def aplicar_filtro(sinal, fs, freq_baixa=0.5, freq_alta=40):
    b, a = filtro_passabanda(freq_baixa, freq_alta, fs)   # Obtém coeficientes
    return filtfilt(b, a, sinal)                          # Filtro sem distorção de fase

#Função principal de análise do ECG 
def analisar_ecg(nome, caminho, duracao):

    sinal_original = np.loadtxt(caminho)        # Carrega o ficheiro
    num_amostras = len(sinal_original)          # Número total de amostras

    fs = 150 if duracao <= 4 else 1000          # Frequência de amostragem adequada

    sinal_filtrado = aplicar_filtro(sinal_original, fs)   # Aplica o filtro

    # === Detecção de picos R ===
    distancia_min = int(0.3 * fs)               # Distância mínima entre picos (300 ms)

    picos, propriedades = find_peaks(
        sinal_filtrado,
        distance=distancia_min,                 # Impede picos demasiado próximos
        height=np.mean(sinal_filtrado) + 0.3 * np.std(sinal_filtrado) # Limite mínimo
    )

    n_picos = n_picos_desejados[nome]          # Número de picos desejado
    if len(picos) > n_picos:                   # Se houver picos a mais
        maiores_idx = np.argsort(propriedades["peak_heights"])[-n_picos:]  # Seleciona maiores
        picos = picos[maiores_idx]             # Guarda apenas esses picos
        picos = np.sort(picos)                

    #Cálculo dos intervalos RR e BPM
    rr_intervals = np.diff(picos) / fs         # Intervalos RR em segundos

    # Se houver RR suficientes, calcula BPM; senão usa fórmula alternativa
    bpm_vals = 60 / rr_intervals if len(rr_intervals) > 0 
    
    bpm_min = round(np.min(bpm_vals), 1)
    bpm_max = round(np.max(bpm_vals), 1)
    bpm_medio = round(np.mean(bpm_vals), 1)


    tempo = np.linspace(0, duracao, num_amostras)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=tempo, y=sinal_original, mode="lines",
        name="Sinal Original", line=dict(color="gray", width=1)
    ))

    fig.add_trace(go.Scatter(
        x=tempo, y=sinal_filtrado, mode="lines",
        name="Sinal Filtrado", line=dict(color="blue", width=1.2)
    ))

    fig.add_trace(go.Scatter(
        x=tempo[picos], y=sinal_filtrado[picos], mode="markers",
        name="Picos R", marker=dict(color="red", size=8)
    ))

    
    fig.update_layout(
        title_text=f"Sinal ECG {'(Repouso)' if 'repouso' in nome else '(Exercício)'} - {duracao}s",
        title_font=dict(size=18),
        template="simple_white",
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
        xaxis_title="Tempo (s)",
        yaxis_title="Amplitude (mV)"
    )

    fig.show()


    return {
        "Ficheiro": nome,
        "Valor Mínimo BPM": bpm_min,
        "Valor Médio BPM": bpm_medio,
        "Valor Máximo BPM": bpm_max,
        "Número de Picos": len(picos)
    }

#Executar análise para cada ficheiro 
resultados = []                                 # Lista onde os resultados vão ser guardados
for nome, caminho in ficheiros.items():         # Percorre todos os sinais
    resultados.append(analisar_ecg(nome, caminho, duracoes[nome]))

#Criação da tabela final 
tabela_resultados = pd.DataFrame(resultados)   

#Mostra tabela interativa 
fig_tabela = go.Figure(
    data=[go.Table(
        header=dict(
            values=list(tabela_resultados.columns),
            fill_color='lightblue',
            align='center',
            font=dict(color='black', size=14)
        ),
        cells=dict(
            values=[tabela_resultados[col] for col in tabela_resultados.columns],
            fill_color='white',
            align='center',
            font=dict(color='black', size=12)
        )
    )]
)

fig_tabela.update_layout(
    title="Resultados da Análise ECG (BPM por Sinal)",
    title_font=dict(size=18)
)

fig_tabela.show()
