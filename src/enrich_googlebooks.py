import pandas as pd
import requests
import os
import time
import json
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("GOOGLE_BOOKS_API_KEY") # Opcional si el tráfico es bajo

INPUT_PATH = "landing/goodreads_books.json"
OUTPUT_PATH = "landing/googlebooks_books.csv"

def search_google_books(query):
    base_url = "https://www.googleapis.com/books/v1/volumes"
    params = {"q": query, "maxResults": 1}
    if API_KEY:
        params["key"] = API_KEY
        
    try:
        r = requests.get(base_url, params=params)
        if r.status_code == 200:
            data = r.json()
            if "items" in data:
                return data["items"][0] # Retornar el primer resultado
    except Exception as e:
        print(f"Error API: {e}")
    return None

def process_enrichment():
    # Cargar datos de Goodreads
    with open(INPUT_PATH, 'r', encoding='utf-8') as f:
        gr_books = json.load(f)
    
    enriched_data = []
    
    for book in gr_books:
        # Estrategia de búsqueda: Título + Autor
        query = f"intitle:{book['title']} inauthor:{book['author']}"
        print(f"Buscando: {query}")
        
        gb_result = search_google_books(query)
        
        if gb_result:
            info = gb_result.get("volumeInfo", {})
            sale = gb_result.get("saleInfo", {})
            
            # Extraer ISBNs
            isbns = info.get("industryIdentifiers", [])
            isbn13 = next((i['identifier'] for i in isbns if i['type'] == 'ISBN_13'), None)
            isbn10 = next((i['identifier'] for i in isbns if i['type'] == 'ISBN_10'), None)
            
            row = {
                "gb_id": gb_result.get("id"),
                "title": info.get("title"),
                "subtitle": info.get("subtitle"),
                "authors": "|".join(info.get("authors", [])),
                "publisher": info.get("publisher"),
                "pub_date": info.get("publishedDate"),
                "language": info.get("language"),
                "categories": "|".join(info.get("categories", [])),
                "isbn13": isbn13,
                "isbn10": isbn10,
                "price_amount": sale.get("listPrice", {}).get("amount"),
                "price_currency": sale.get("listPrice", {}).get("currencyCode"),
                "source": "google_books"
            }
            enriched_data.append(row)
        
        time.sleep(0.5) # Respetar límites de API

    # Guardar CSV
    df = pd.DataFrame(enriched_data)
    df.to_csv(OUTPUT_PATH, index=False, sep=',', encoding='utf-8')
    print(f"Enriquecimiento completado. Guardado en {OUTPUT_PATH}")

if __name__ == "__main__":
    process_enrichment()