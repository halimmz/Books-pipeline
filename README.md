# Mini-Pipeline de Libros (ETL)

## 1. Descripción del Proyecto
Este proyecto implementa un flujo de datos (pipeline) tipo **ETL** (Extract, Transform, Load) para procesar información sobre libros.
El objetivo es obtener datos crudos mediante **Scraping** (Goodreads), enriquecerlos mediante una **API pública** (Google Books) y consolidarlos en un **Modelo Canónico** estandarizado en formato Parquet, asegurando la calidad y trazabilidad del dato.

### Flujo de Datos
1.  **Extracción (Scraping):** Búsqueda de libros (temática "Data Science") en Goodreads.
2.  **Enriquecimiento:** Búsqueda de metadatos detallados (ISBN, editorial, precios) en Google Books API.
3.  **Integración:** Normalización, limpieza, deduplicación y generación de tablas `dim_book` (Golden Record).

---

## 2. Estructura del Repositorio

```text
books-pipeline/
├── .env                  # Variables de entorno (API Keys)
├── README.md             # Documentación principal
├── requirements.txt      # Dependencias del proyecto
├── docs/
│   ├── quality_metrics.json  # Métricas de calidad generadas automáticamente
│   └── schema.md             # Documentación del modelo de datos
├── landing/              # Zona de aterrizaje (Archivos crudos)
│   ├── goodreads_books.json
│   └── googlebooks_books.csv
├── src/                  # Código fuente
│   ├── scrape_goodreads.py    # Script de extracción
│   ├── enrich_googlebooks.py  # Script de enriquecimiento
│   └── integrate_pipeline.py  # Script de transformación e integración
└── standard/             # Zona refinada (Archivos finales)
    ├── dim_book.parquet
    └── book_source_detail.parquet