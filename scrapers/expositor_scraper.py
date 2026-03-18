import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from utils.driver import get_driver

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def obtener_expositores(url: str, max_iter: int = 50):
    driver = get_driver()
    wait = WebDriverWait(driver, 30)
    nombres = []

    logging.info(f"Cargando página: {url}")
    driver.get(url)

    try:
        wait.until(EC.presence_of_element_located(
            (By.XPATH, "//div[contains(@class,'resultados__caja')]//p[string-length(text()) > 2]")
        ))
    except TimeoutException:
        logging.warning("No se encontraron expositores en 30 segundos. Exportando lo que haya...")
        driver.quit()
        return nombres

    logging.info("Cargando expositores en tiempo real...")

    intentos_consecutivos = 0
    max_intentos = 10

    for _ in range(max_iter):

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        try:
            wait.until(EC.presence_of_all_elements_located(
                (By.XPATH, "//div[contains(@class,'resultados__caja')]")
            ))
        except TimeoutException:
            logging.info("No aparecieron más cajas tras el scroll.")
            break

        cajas = driver.find_elements(By.XPATH, "//div[contains(@class,'resultados__caja')]")
        nuevos = False
        for caja in cajas:
            textos = [p.text.strip() for p in caja.find_elements(By.TAG_NAME, "p")]
            if textos:
                nombre = textos[0]
                if nombre and nombre not in nombres:
                    nombres.append(nombre)
                    nuevos = True

        if nuevos:
            intentos_consecutivos = 0

        try:
            boton = driver.find_element(
                By.XPATH,
                "//a[contains(.,'Cargar')] | //button[contains(.,'Cargar')]"
            )
            if boton.is_displayed():
                driver.execute_script("arguments[0].click();", boton)
                logging.info("Cargando más...")

                try:
                    wait.until(EC.presence_of_all_elements_located(
                        (By.XPATH, "//div[contains(@class,'resultados__caja')]")
                    ))
                except TimeoutException:
                    logging.warning("El botón 'Cargar más' no trajo nuevos resultados.")
                    break

                intentos_consecutivos += 1
                if intentos_consecutivos >= max_intentos:
                    logging.warning("Se repitió 'Cargar más' demasiadas veces. Cerrando bucle.")
                    break
            else:
                break
        except NoSuchElementException:
            logging.info("No hay más expositores para cargar.")
            break

    logging.info(f"TOTAL FINAL: {len(nombres)}")
    driver.quit()
    return nombres
