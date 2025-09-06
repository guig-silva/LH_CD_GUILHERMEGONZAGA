import pandas as pd
import requests
import time
import os

# --- Configuração ---
# Coloque sua chave de API do TMDb aqui. É fundamental para o script funcionar.
# Você pode obter uma gratuitamente em: https://www.themoviedb.org/settings/api
TMDB_API_KEY = ""  # <-- INSIRA SUA CHAVE DE API AQUI

# URL base da API do TMDb
API_BASE_URL = "https://api.themoviedb.org/3"

def get_movie_id(api_key, movie_title, release_year):
    """
    Buscando ID do filme no TMDb usando título e ano de lançamento
    """
    if not api_key:
        print("Erro: A chave da API do TMDb não foi definida.")
        return None

    search_url = f"{API_BASE_URL}/search/movie"
    params = {
        'api_key': api_key,
        'query': movie_title,
        'year': release_year,
        'language': 'en-US' # Você pode mudar para 'en-US' se preferir
    }
    try:
        response = requests.get(search_url, params=params)
        response.raise_for_status()  # Lança um erro para respostas ruins (4xx ou 5xx)
        data = response.json()
        
        # Se houver resultados, retorna o ID do primeiro filme da lista.
        # A busca por título + ano geralmente retorna o filme correto como primeiro resultado.
        if data['results']:
            return data['results'][0]['id']
        else:
            print(f"  - Filme '{movie_title}' ({release_year}) não encontrado.")
            return None
    except requests.exceptions.RequestException as e:
        print(f"  - Erro de conexão ao buscar ID para '{movie_title}': {e}")
        return None

def get_movie_budget(api_key, movie_id):
    """
    Busca o orçamento de um filme no TMDb usando seu ID.
    """
    if not api_key or not movie_id:
        return 0

    movie_url = f"{API_BASE_URL}/movie/{movie_id}"
    params = {
        'api_key': api_key,
        'language': 'pt-BR'
    }
    try:
        response = requests.get(movie_url, params=params)
        response.raise_for_status()
        data = response.json()
        
        # Retorna o orçamento. Se for 0, o TMDb geralmente não tem o dado.
        return data.get('budget', 0)
    except requests.exceptions.RequestException as e:
        print(f"  - Erro de conexão ao buscar orçamento para o filme ID {movie_id}: {e}")
        return 0

def main():
    """
    Função principal que orquestra a leitura do arquivo, busca dos dados e gravação do novo arquivo.
    """
    print("--- Script para Adicionar Orçamento de Filmes ---")

    if not TMDB_API_KEY:
        print("\nERRO: Por favor, edite o arquivo 'obter_orcamentos.py' e insira sua chave de API do TMDb na variável 'TMDB_API_KEY'.")
        return

    # Pede o caminho do arquivo de dados
    input_file_path = input("Por favor, arraste seu arquivo CSV para esta janela e pressione Enter: ").strip().replace("'", "")
    
    if not os.path.exists(input_file_path):
        print(f"\nErro: O arquivo '{input_file_path}' não foi encontrado. Verifique o caminho e tente novamente.")
        return

    print(f"\nLendo o arquivo: {input_file_path}")
    df = pd.read_csv(input_file_path)

    # Verifica se as colunas necessárias existem
    required_columns = ['series_title', 'released_year']
    if not all(col in df.columns for col in required_columns):
        print(f"Erro: O arquivo CSV deve conter as colunas '{required_columns[0]}' e '{required_columns[1]}'.")
        return

    # Cria a coluna 'Budget' se ela não existir
    if 'budget' not in df.columns:
        df['budget'] = 0

    print(f"\nIniciando a busca de orçamentos para {len(df)} filmes. Isso pode levar alguns minutos...")

    # Itera sobre cada filme no DataFrame
    for index, row in df.iterrows():
        movie_title = row['series_title']
        release_year = row['released_year']
        
        print(f"Processando [{index + 1}/{len(df)}]: {movie_title} ({release_year})")
        
        # Busca o ID do filme
        movie_id = get_movie_id(TMDB_API_KEY, movie_title, release_year)
        
        # Se o ID foi encontrado, busca o orçamento
        if movie_id:
            budget = get_movie_budget(TMDB_API_KEY, movie_id)
            if budget > 0:
                df.at[index, 'budget'] = budget
                print(f"  - Orçamento encontrado: ${budget:,.2f}")
            else:
                print("  - Orçamento não disponível no TMDb.")
        
        # Pausa para não sobrecarregar a API
        time.sleep(0.25)

    # Salva o novo arquivo
    output_file_path = "../data/desafio_indicium_imdb_budget.csv"
    print(f"\nSalvando os resultados em '{output_file_path}'...")
    df.to_csv(output_file_path, index=False)
    
    print("\n--- Processo Concluído! ---")
    print(f"Seu novo arquivo '{output_file_path}' foi criado com a coluna 'budget' preenchida.")


if __name__ == "__main__":
    main()
