import requests
import os
from datetime import datetime
import time
import random
import sys

# Função para enviar a requisição POST com tentativas automáticas
def send_request(tmdb_id, headers, data, max_retries=1):
    url = "https://spaceflix.online/admin/tmdb-store"

    # Atualizando o ID no payload
    data["tmdb_id"] = tmdb_id

    retries = 0
    while retries < max_retries:
        try:
            # Enviando a requisição POST
            response = requests.post(url, headers=headers, data=data, timeout=5)

            # Verificando o status da requisição
            if response.status_code == 200:
                print(f"ID {tmdb_id}: Requisição realizada com sucesso!")
                return True
            elif response.status_code == 429:  # Too Many Requests
                retry_after = int(response.headers.get('Retry-After', 5))
                print(f"ID {tmdb_id}: Limite de requisições atingido. Aguardando {retry_after} segundos...")
                time.sleep(retry_after)
                retries += 1
                continue
            else:
                print(f"ID {tmdb_id}: Falha na requisição. Status code: {response.status_code}")
                time.sleep(0.5)
                retries += 1
        except requests.RequestException as e:
            print(f"ID {tmdb_id}: Erro na requisição: {e}")
            time.sleep(0.5)
            retries += 1
        except Exception as e:
            print(f"ID {tmdb_id}: Erro inesperado: {e}")
            time.sleep(0.5)
            retries += 1

    print(f"ID {tmdb_id}: Máximo de tentativas excedido. Pulando para o próximo ID.")
    return False

# Função para ler IDs de TMDB de um arquivo TXT
def get_tmdb_ids_from_file(filename):
    try:
        with open(filename, 'r') as file:
            # Lê as linhas do arquivo e remove espaços em branco
            return [line.strip() for line in file.readlines() if line.strip()]
    except FileNotFoundError:
        print(f"Arquivo {filename} não encontrado.")
        return []
    except Exception as e:
        print(f"Erro ao ler o arquivo {filename}: {e}")
        return []

# Função para ler IDs já processados de um arquivo TXT
def get_processed_ids(filename):
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as file:
                return [line.strip() for line in file.readlines() if line.strip()]
        except Exception as e:
            print(f"Erro ao ler o arquivo {filename}: {e}")
            return []
    return []

# Função para salvar IDs processados em um arquivo TXT
def save_processed_ids(filename, processed_ids):
    with open(filename, 'w') as file:
        for id in processed_ids:
            file.write(f"{id}\n")

# Função para adicionar um ID processado ao arquivo
def add_processed_id(filename, processed_id):
    with open(filename, 'a') as file:
        file.write(f"{processed_id}\n")

# Função para gerar relatório de conclusão
def gerar_relatorio(total_ids, ids_processados):
    data_hora = datetime.now().strftime("%d-%m-%Y_%H-%M-%S")
    nome_arquivo = f"relatorio_{data_hora}.txt"
    
    with open(nome_arquivo, 'w', encoding='utf-8') as file:
        file.write("=== RELATÓRIO DE INSERÇÃO DE FILMES ===\n\n")
        file.write(f"Data e Hora de Conclusão: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
        file.write(f"Total de IDs Processados: {len(ids_processados)}\n")
        file.write(f"Total de IDs no Arquivo: {total_ids}\n")
        file.write(f"IDs Restantes: {total_ids - len(ids_processados)}\n\n")
        
        if len(ids_processados) > 0:
            file.write("IDs Processados com Sucesso:\n")
            for id in sorted(ids_processados):
                file.write(f"- {id}\n")
        else:
            file.write("Nenhum ID foi processado nesta execução.\n")
        
        file.write("\n=== FIM DO RELATÓRIO ===")
    
    print(f"\nRelatório gerado com sucesso: {nome_arquivo}")

# Função principal para enviar requisições para todos os IDs
def main():
    # Caminho para os arquivos TXT
    input_filename = 'tmdb_ids.txt'
    processed_filename = 'processed_ids.txt'
    
    try:
        tmdb_ids = get_tmdb_ids_from_file(input_filename)
        processed_ids = set(get_processed_ids(processed_filename))
        total_inicial = len(tmdb_ids)
        novos_processados = set()
        
        ids_restantes = [id for id in tmdb_ids if id not in processed_ids]
        
        if not ids_restantes:
            print("Todos os IDs já foram processados!")
            gerar_relatorio(total_inicial, novos_processados)
            print("Encerrando o programa...")
            sys.exit(0)
            
        print(f"Total de IDs: {total_inicial}")
        print(f"IDs já processados: {len(processed_ids)}")
        print(f"IDs restantes: {len(ids_restantes)}")

        if ids_restantes:
            headers = {
                "Host": "spaceflix.online",
                "Connection": "keep-alive",
                "sec-ch-ua-platform": "\"Windows\"",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36 Edg/134.0.0.0",
                "sec-ch-ua": "\"Chromium\";v=\"134\", \"Not:A-Brand\";v=\"24\", \"Microsoft Edge\";v=\"134\"",
                "sec-ch-ua-mobile": "?0",
                "Accept": "*/*",
                "Origin": "https://spaceflix.online",
                "Sec-Fetch-Site": "same-origin",
                "Sec-Fetch-Mode": "cors",
                "Sec-Fetch-Dest": "empty",
                "Referer": "https://spaceflix.online/admin/tmdb-fetch?type=movie&q=venom&sortable=popularity.desc",
                "Accept-Encoding": "gzip, deflate, br, zstd",
                "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6,pt-PT;q=0.5",
                "Cookie": "XSRF-TOKEN=eyJpdiI6IkdUbXMxU2NhbFZpNnB5WFBaNU9Hdmc9PSIsInZhbHVlIjoiQlhzMDEzdkFXaFl6VTRUcC8zOXV2VE9GWmR3a3VDWEtoMUw1bnI5RTVuVTVOQTZyWXRUck0wV2VQZk5mdmptUFBLOWs4dzMrbUtOYXhyYUpsMEJnOERuOWRnSE15bkNuSHI0QTJvZVJpY3cvVEZOQ0oxSGhha3ZZaUxENk5oTmQiLCJtYWMiOiIwMmU4MGFkMzlkN2RmZjNmMDU0YjI0NjdjMjVlYzBkMjFlYTZhZmFhOTVmMTFiMmUwMzI1MDc4M2IxMjlhNDBjIiwidGFnIjoiIn0%3D; laravel_session=eyJpdiI6InFkZm5lMXVPWGU2MmFwVkpJUnpBaUE9PSIsInZhbHVlIjoiNHg5T3VWcFl6eitFbkdlNG85b2xaUjIxR1BRRWRMMXg4eU44dmw5Umx1aFRnYWNVbllqM1d2YVQrZkJ5WXJUZmhublpiOTQzRVdjbDQ0S0tLWVlWcnRFbVZ5QjZwU2NuT1hIUDhIMDhrN1FsOENwVHpRTUxYNWd4TVIwWGIySDgiLCJtYWMiOiI2MWE2OTc3OGExZjI0NDVmNzIxYjhkY2U4YzJmNThlOWU3MDJjMTBhNjMyODU1ZDRiNWE4YzVkOWU5OTMzN2M2IiwidGFnIjoiIn0%3D"
            }

            data = {
                "_token": "YLq5uH0FWVkWSfdyEV2f2h0qqTNaFFUhDf6lyYZb",
                "type": "movie",
                "import_people": "disable",
                "2embed": "disable",
                "vidsrc": "enable",
                "add_season": "disable",
                "add_episode": "disable"
            }

            for tmdb_id in ids_restantes:
                try:
                    # Atualiza o tmdb_id no data antes de enviar a requisição
                    data["tmdb_id"] = tmdb_id
                    success = send_request(tmdb_id, headers, data)
                    if success:
                        processed_ids.add(tmdb_id)
                        novos_processados.add(tmdb_id)
                        # Salva o ID imediatamente após o sucesso
                        add_processed_id(processed_filename, tmdb_id)
                        print(f"ID {tmdb_id} salvo na lista de processados")
                    else:
                        print(f"ID {tmdb_id} não processado. Tentando o próximo...")
                except Exception as e:
                    print(f"Erro ao processar ID {tmdb_id}: {e}")
                    print("Continuando com o próximo ID...")

            # Gera o relatório ao finalizar o lote
            gerar_relatorio(total_inicial, novos_processados)
            print("Processamento concluído! Encerrando o programa...")
            sys.exit(0)
            
        else:
            print("Nenhum ID de TMDB encontrado para processar.")
            gerar_relatorio(0, set())
            print("Encerrando o programa...")
            sys.exit(0)
            
    except Exception as e:
        print(f"Erro geral durante a execução: {e}")
        print("Encerrando o programa devido a um erro...")
        sys.exit(1)

if __name__ == "__main__":
    main()
