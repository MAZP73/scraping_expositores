import logging
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from scrapers.expositor_scraper import obtener_expositores
from services.excel_service import save_to_excel

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def scrape_and_save(url: str):
    nombre_feria = url.split("//")[-1].split("/")[0].replace(".", "_")
    logging.info(f"Extrayendo expositores de {nombre_feria}...")

    try:
        datos = obtener_expositores(url)
        logging.info(f"Total encontrados en {nombre_feria}: {len(datos)}")
        save_to_excel(datos, nombre_feria)
    except Exception as e:
        logging.error(f"Error procesando {nombre_feria}: {e}")

def main():
    urls = [
        "https://chocoshow.co/es/catalogo-expositores/",
        "https://cafesdecolombiaexpo.com/es/catalogo-expositores/",
        "https://www.feriainternacional.com/es/catalogo-expositores/",
        "https://gransaloninmobiliario.com/es/catalogo-expositores/",
        "https://www.colombiaplast.org/es/catalogo-expositores/"
    ]

    max_workers = min(len(urls), os.cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(scrape_and_save, url): url for url in urls}
        for future in as_completed(futures):
            url = futures[future]
            try:
                future.result()
            except Exception as e:
                logging.error(f"Scraper falló en {url}: {e}")

if __name__ == "__main__":
    main()
