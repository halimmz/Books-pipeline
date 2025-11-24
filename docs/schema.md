# Esquema del Modelo de Datos - Books Pipeline

## 1. Modelo Conceptual
El modelo canónico centraliza la información en la entidad `dim_book`. La deduplicación se basa preferentemente en el **ISBN-13**. Si no existe, se utiliza una clave subrogada basada en el ID de Google Books.

## 2. Diccionario de Datos: dim_book.parquet

| Campo | Tipo | Descripción | Ejemplo | Fuente Prioritaria |
|-------|------|-------------|---------|--------------------|
| `book_id` | String | Clave primaria (ISBN13 o ID interno) | "9781234567890" | Calculado |
| `title` | String | Título oficial del libro | "Data Science for Business" | Google Books |
| `authors` | String | Lista de autores (sep: Pipe `|`) | "Foster Provost|Tom Fawcett" | Google Books |
| `pub_date` | Date | Fecha de publicación (ISO 8601) | 2013-08-19 | Google Books |
| `isbn13` | String | Identificador internacional | "9781449361327" | Google Books |
| `price` | Float | Precio de lista | 25.50 | Google Books |
| `currency` | String | Moneda (ISO-4217) | EUR | Google Books |
| `rating_avg` | Float | Puntuación media de usuarios | 4.35 | Goodreads |
| `language` | String | Código idioma (BCP-47) | en | Google Books |

## 3. Reglas de Calidad
1. **Unicidad:** No pueden existir dos filas con el mismo `isbn13`.
2. **Integridad:** El campo `title` no puede ser nulo.
3. **Normalización:**
   - Fechas convertidas a `YYYY-MM-DD`.
   - Precios convertidos a numérico decimal (punto).