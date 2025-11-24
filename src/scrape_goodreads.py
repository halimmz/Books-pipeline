import requests
from bs4 import BeautifulSoup
import json
import time
import random
import os

# Configuración
SEARCH_TERM = "data science"
URL = f"https://www.goodreads.com/search?q={SEARCH_TERM}"
OUTPUT_PATH = "landing/goodreads_books.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9"
}

def scrape_goodreads():
    print(f"Iniciando scraping en: {URL}")
    response = requests.get(URL, headers=HEADERS)
    
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')
    books_data = []
    
    # Selector típico de filas de libros en Goodreads (puede variar)
    table_rows = soup.find_all('tr', itemtype="http://schema.org/Book")

    print(f"Libros encontrados: {len(table_rows)}")

    for row in table_rows[:15]:  # Limitamos a 15
        try:
            # Título
            title_tag = row.find('a', class_='bookTitle')
            title = title_tag.text.strip() if title_tag else None
            book_url = "https://www.goodreads.com" + title_tag['href'] if title_tag else None
            
            # Autor
            author_tag = row.find('a', class_='authorName')
            author = author_tag.text.strip() if author_tag else None
            
            # Rating (suelen venir como "4.50 avg rating — 100 ratings")
            minirating_tag = row.find('span', class_='minirating')
            rating_text = minirating_tag.text.strip() if minirating_tag else ""
            
            # Extracción básica de rating con split
            parts = rating_text.split(' — ')
            rating = parts[0].replace(' avg rating', '') if len(parts) > 0 else None
            ratings_count = parts[1].replace(' ratings', '').replace(',', '') if len(parts) > 1 else None

            books_data.append({
                "title": title,
                "author": author,
                "rating": rating,
                "ratings_count": ratings_count,
                "book_url": book_url,
                "source": "goodreads"
            })
            
            # Pausa ética
            time.sleep(random.uniform(0.5, 1.5))
            
        except Exception as e:
            print(f"Error procesando libro: {e}")

    # Guardar JSON
    os.makedirs("landing", exist_ok=True)
    with open(OUTPUT_PATH, 'w', encoding='utf-8') as f:
        json.dump(books_data, f, indent=4, ensure_ascii=False)
    
    print(f"Datos guardados en {OUTPUT_PATH}. Total registros: {len(books_data)}")

if __name__ == "__main__":
    scrape_goodreads()