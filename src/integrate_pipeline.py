import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

# Rutas
LANDING_JSON = "landing/goodreads_books.json"
LANDING_CSV = "landing/googlebooks_books.csv"
STD_DIM_BOOK = "standard/dim_book.parquet"
STD_SOURCE = "standard/book_source_detail.parquet"
METRICS_JSON = "docs/quality_metrics.json"

def normalize_isbn(isbn):
    """Limpia guiones y espacios del ISBN"""
    if pd.isna(isbn): return None
    # Convertir a string, quitar decimales (.0) si aparecen y limpiar caracteres
    s = str(isbn).replace("-", "").replace(" ", "")
    if s.endswith('.0'):
        s = s[:-2]
    return s

def normalize_date(date_str):
    """Intenta convertir a ISO YYYY-MM-DD"""
    if pd.isna(date_str): return None
    try:
        return pd.to_datetime(date_str).strftime('%Y-%m-%d')
    except:
        return None

def run_integration():
    print("--- Iniciando Integración ---")

    # 1. Carga de datos (Raw)
    if not os.path.exists(LANDING_JSON) or not os.path.exists(LANDING_CSV):
        print("ERROR: Faltan archivos en landing/. Ejecuta los pasos 1 y 2 primero.")
        return

    df_gr = pd.read_json(LANDING_JSON)
    df_gb = pd.read_csv(LANDING_CSV)

    # 2. Pre-procesamiento y Normalización
    
    # GOODREADS (GR)
    # Creamos isbn13 en GR para tener la columna, aunque venga vacía
    df_gr['isbn13'] = None 
    df_gr['source_name'] = 'goodreads'
    # Normalizamos título para poder cruzar
    df_gr['title_norm'] = df_gr['title'].astype(str).str.lower().str.strip()
    
    # GOOGLE BOOKS (GB)
    df_gb['isbn13'] = df_gb['isbn13'].apply(normalize_isbn)
    df_gb['pub_date'] = df_gb['pub_date'].apply(normalize_date)
    df_gb['source_name'] = 'google_books'
    df_gb['title_norm'] = df_gb['title'].astype(str).str.lower().str.strip()

    # 3. Unión Vertical (Concatenación para book_source_detail)
    # Alineamos columnas clave para el detalle de fuentes
    
    # Seleccionamos columnas que existan
    cols_gr = ['title', 'source_name', 'book_url']
    cols_gb = ['title', 'isbn13', 'source_name', 'gb_id']
    
    df_source_detail = pd.concat([
        df_gr[cols_gr].rename(columns={'book_url': 'source_url'}),
        df_gb[cols_gb].rename(columns={'gb_id': 'source_id'})
    ], ignore_index=True)
    
    df_source_detail['ingest_ts'] = datetime.now().isoformat()

    # 4. Lógica de Supervivencia (Consolidación en dim_book)
    
    # Hacemos el merge. Como 'isbn13' existe en ambos, Pandas los renombrará a isbn13_gb y isbn13_gr
    merged = pd.merge(
        df_gb, 
        df_gr, 
        left_on='title_norm', 
        right_on='title_norm', 
        how='left', 
        suffixes=('_gb', '_gr')
    )
    
    # Construcción de dim_book
    dim_book = pd.DataFrame()
    
    # CORRECCIÓN AQUÍ: Usamos 'isbn13_gb' porque el merge cambió el nombre
    dim_book['book_id'] = merged['isbn13_gb'].fillna(merged['gb_id']) 
    
    dim_book['title'] = merged['title_gb'].fillna(merged['title_gr'])
    
    # Mapeo de autores: 'authors' (de GB) vs 'author' (de GR)
    dim_book['authors'] = merged['authors'].fillna(merged['author']) 
    
    dim_book['publisher'] = merged['publisher']
    dim_book['pub_date'] = merged['pub_date']
    
    # CORRECCIÓN AQUÍ: Usamos 'isbn13_gb'
    dim_book['isbn13'] = merged['isbn13_gb']
    
    dim_book['language'] = merged['language'].fillna('und') 
    dim_book['price'] = merged['price_amount']
    dim_book['currency'] = merged['price_currency']
    dim_book['rating_avg'] = merged['rating'] 
    dim_book['updated_at'] = datetime.now()

    # Deduplicar por ID para asegurar unicidad
    dim_book = dim_book.drop_duplicates(subset=['book_id'])
    
    # 5. Guardar Parquet
    os.makedirs("standard", exist_ok=True)
    os.makedirs("docs", exist_ok=True)
    
    dim_book.to_parquet(STD_DIM_BOOK, index=False)
    df_source_detail.to_parquet(STD_SOURCE, index=False)
    
    # 6. Métricas de Calidad
    metrics = {
        "total_rows_canonical": len(dim_book),
        "sources_count": df_source_detail['source_name'].value_counts().to_dict(),
        "null_isbn13_percent": round(dim_book['isbn13'].isnull().mean() * 100, 2),
        "null_price_percent": round(dim_book['price'].isnull().mean() * 100, 2),
        "execution_date": datetime.now().isoformat()
    }
    
    with open(METRICS_JSON, 'w') as f:
        json.dump(metrics, f, indent=4)

    print("Integración completada con éxito.")
    print(f"Archivos generados en 'standard/'. Métricas guardadas en {METRICS_JSON}")

if __name__ == "__main__":
    run_integration()