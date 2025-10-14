import time
import logging
import json
import pandas as pd
import os
import glob
import threading
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class ModularScraper:
    """
    Um scraper modular para coletar dados de portais jurídicos.
    """
    def __init__(self):
        """
        Inicializa o scraper, configurando o diretório de download, logging e o driver do Selenium.
        """
        self.download_dir = os.path.join(os.getcwd(), "downloads")
        self.setup_download_directory()
        self.setup_logging()
        self.driver = self.setup_visual_driver()
        self.collected_data = {}

    def setup_download_directory(self):
        """
        Garante que o diretório de downloads exista.
        """
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)
        # A impressão foi movida para a função principal para evitar saídas concorrentes.

    def setup_logging(self):
        """
        Configura o sistema de logging para registrar as ações em um arquivo (com encoding UTF-8) e no console.
        """
        # Remove handlers anteriores para evitar duplicação de logs em execuções no mesmo processo
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - [%(threadName)s] - %(levelname)s - %(message)s',
            handlers=[
                # Garante que o arquivo de log seja escrito em UTF-8 para suportar quaisquer caracteres.
                logging.FileHandler('scraping.log', encoding='utf-8'),
                logging.StreamHandler() # Log para o console. Erros de encode aqui são do ambiente (ex: console do Windows).
            ]
        )
        self.logger = logging.getLogger(__name__)

    def setup_visual_driver(self):
        """
        Configura e inicializa uma instância do Chrome visível com opções para download automático.
        """
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        # Para executar sem interface gráfica, descomente a linha abaixo
        chrome_options.add_argument("--headless") 
        chrome_options.add_argument("--window-size=1920,1080") # Garante uma resolução de tela consistente
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        prefs = {
            "download.default_directory": self.download_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": False,
            "profile.default_content_settings.popups": 0
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        driver = webdriver.Chrome(options=chrome_options)
        self.logger.info("Navegador visual iniciado com configuração de download automático.")
        return driver

    def wait_for_element(self, by, value, timeout=10, element_name="Elemento"):
        """
        Aguarda a presença de um elemento na página.
        """
        self.logger.info(f"Aguardando pelo elemento: {element_name} ({by}: {value})")
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, value))
            )
            self.logger.info(f"Elemento '{element_name}' encontrado.")
            return element
        except TimeoutException:
            self.logger.error(f"Timeout ao esperar pelo elemento: {element_name}")
            raise

    def wait_for_download_complete(self, timeout=60, extension=".xls"):
        """
        Aguarda a conclusão de um download, verificando a ausência de arquivos temporários.
        """
        self.logger.info(f"Aguardando a conclusão do download do arquivo {extension}...")
        start_time = time.time()
        while time.time() - start_time < timeout:
            downloading_files = glob.glob(os.path.join(self.download_dir, "*.crdownload"))
            if not downloading_files:
                files = glob.glob(os.path.join(self.download_dir, f"*{extension}"))
                if files:
                    latest_file = max(files, key=os.path.getctime)
                    if os.path.getsize(latest_file) > 0:
                        self.logger.info(f"Download concluído: {os.path.basename(latest_file)}")
                        return latest_file
            time.sleep(1)
        
        self.logger.error("Timeout: O download do arquivo não foi concluído a tempo.")
        return None

    def convert_xls_to_json(self, file_path):
        """
        Converte arquivo para JSON. Agora trata arquivos que são HTML e corrige valores NaN.
        """
        try:
            self.logger.info(f"Iniciando conversao para JSON: {os.path.basename(file_path)}")
            
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Arquivo nao encontrado: {file_path}")
            
            if os.path.getsize(file_path) == 0:
                raise ValueError("Arquivo baixado esta vazio")

            df = None
            try:
                self.logger.info("Tentando ler o arquivo como XLS com engine 'xlrd'")
                df = pd.read_excel(file_path, engine='xlrd')
                self.logger.info("Arquivo lido com sucesso como XLS.")
            except Exception as e:
                if "Expected BOF record" in str(e):
                    self.logger.warning(f"Falha ao ler como XLS. O arquivo parece ser HTML. Tentando ler como HTML.")
                    tables = pd.read_html(file_path, encoding='utf-8')
                    if not tables:
                        raise ValueError("Nenhuma tabela encontrada no arquivo HTML.")
                    df = tables[0]
                    self.logger.info("Arquivo lido com sucesso como tabela HTML.")
                else:
                    self.logger.error(f"Erro inesperado ao ler o arquivo: {e}")
                    raise

            if df is None:
                raise ValueError("Nao foi possivel extrair os dados do arquivo.")

            df = df.fillna('')
            
            self.logger.info(f"Colunas encontradas: {list(df.columns)}")
            data = df.to_dict('records')
            
            self.logger.info(f"Conversao concluida: {len(data)} registros convertidos")
            return data
            
        except ImportError:
            self.logger.error("A dependencia 'xlrd' nao foi encontrada. Por favor, instale-a com: pip install xlrd")
            raise
        except Exception as e:
            self.logger.error(f"Erro critico na conversao para JSON: {e}")
            raise

    def execute_stj_search(self, recipe):
        """
        Executa uma rotina de busca no STJ, garantindo a seleção exclusiva dos checkboxes.
        """
        self.logger.info(f"Iniciando rotina de coleta para: {recipe['SITE']}")
        print(f"\n[{threading.current_thread().name}] INICIANDO: {recipe['SITE']}")

        try:
            self.driver.get(recipe['URL'])
            
            self.logger.info("Garantindo que todos os filtros de tipo estejam desmarcados antes de começar.")
            
            try:
                cb_todos_geral = self.driver.find_element(By.ID, "todos_precedentes")
                if cb_todos_geral.is_selected():
                    self.logger.info("Desmarcando checkbox 'Todos'.")
                    self.driver.execute_script("arguments[0].click();", cb_todos_geral)
            except NoSuchElementException:
                self.logger.warning("Checkbox 'todos_precedentes' não encontrado.")

            all_type_checkboxes = self.driver.find_elements(By.CSS_SELECTOR, "input[name='tipo_pesquisa']")
            for checkbox in all_type_checkboxes:
                if checkbox.is_selected():
                    value = checkbox.get_attribute('value')
                    self.logger.info(f"Desmarcando filtro pré-selecionado: valor='{value}'")
                    self.driver.execute_script("arguments[0].click();", checkbox)
            
            cb_tipo_alvo = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Checkbox tipo'], element_name=f"Checkbox alvo '{recipe['OBJETIVO']}'")
            if not cb_tipo_alvo.is_selected():
                self.logger.info(f"Marcando o checkbox alvo: {recipe['ELEMENTOS']['Checkbox tipo']}")
                self.driver.execute_script("arguments[0].click();", cb_tipo_alvo)

            btn_pesquisar = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Botão pesquisar'], element_name="Botão 'Pesquisar'")
            self.driver.execute_script("arguments[0].click();", btn_pesquisar)

            dropdown = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Dropdown quantidade'], element_name="Dropdown 'Resultados por Página'", timeout=20)
            select = Select(dropdown)
            select.select_by_value("-1")
            
            self.logger.info("Aguardando o carregamento de todos os resultados...")
            self.wait_for_element(By.CSS_SELECTOR, ".container.containerDocumento:last-child", timeout=90, element_name="Último documento da lista")
            time.sleep(2) # Pausa final para garantir renderização de scripts.

            dados_documentos = self.coletar_documentos_stj_fast()
            
            nome_arquivo = self.save_data(recipe['SITE'], dados_documentos)
            
            print(f"\n--- RELATÓRIO DA COLETA: {recipe['SITE']} ---")
            print(f"Documentos coletados: {len(dados_documentos)}")
            print(f"Arquivo JSON salvo em: {nome_arquivo}")
            
            return dados_documentos

        except Exception as e:
            self.logger.error(f"Erro na execução da rotina para {recipe['SITE']}: {e}", exc_info=True)
            raise

    def coletar_documentos_stj_fast(self):
        """
        OTIMIZAÇÃO: Percorre a lista de resultados e extrai as informações de cada documento
        usando um único script JavaScript para maior velocidade.
        """
        self.logger.info("Iniciando coleta otimizada de documentos via JavaScript.")
        
        js_script = """
            const containers = document.querySelectorAll('.container.containerDocumento');
            const allData = [];

            function getText(element, selector) {
                const el = element.querySelector(selector);
                return el ? el.innerText.trim() : null;
            }

            containers.forEach(container => {
                const data = {};

                data['documento_titulo'] = getText(container, '.tituloDocumento');
                data['assuntos'] = getText(container, '.popupBox');
                
                const headerRows = container.querySelectorAll("div:nth-of-type(2) > div[class*='p-0']");
                if (headerRows.length === 4) {
                    data['tema_iac_numero'] = getText(headerRows[0], ".dados_campo_processo.fonte_destaque");
                    data['situacao'] = getText(headerRows[1], ".dados_campo_processo");
                    data['orgao_julgador'] = getText(headerRows[2], ".dados_campo_processo");
                    data['ramo_direito'] = getText(headerRows[3], ".dados_campo_processo");
                }

                const fields = [
                    { key: 'questao_submetida', text: 'Questão submetida a julgamento' },
                    { key: 'tese_firmada', text: 'Tese Firmada' },
                    { key: 'anotacoes_nugepnac', text: 'Anotações NUGEPNAC' },
                    { key: 'delimitacao_julgado', text: 'Delimitação do Julgado' },
                    { key: 'repercussao_geral', text: 'Repercussão Geral' }
                ];

                fields.forEach(field => {
                    const titleElement = Array.from(container.querySelectorAll('.titulo_campo')).find(el => el.innerText.trim() === field.text);
                    if (titleElement) {
                        const valueElement = titleElement.nextElementSibling;
                        data[field.key] = valueElement ? valueElement.innerText.trim() : null;
                    } else {
                        data[field.key] = null;
                    }
                });

                const processos_elements = container.querySelectorAll(".cabecalho_processo a");
                data['processos_relacionados'] = Array.from(processos_elements).map(proc => ({
                    numero: proc.innerText.trim(),
                    link: proc.href
                }));
                
                const lastUpdateEl = container.querySelector("div[style*='font-style: italic'] div");
                data['ultima_atualizacao'] = lastUpdateEl ? lastUpdateEl.innerText.replace('Última atualização:', '').trim() : null;

                allData.push(data);
            });

            return JSON.stringify(allData);
        """
        
        json_string_data = self.driver.execute_script(js_script)
        dados_coletados = json.loads(json_string_data)
        
        self.logger.info(f"Coleta otimizada concluída. {len(dados_coletados)} documentos processados.")
        return dados_coletados


    def execute_jurisprudencia_repercussao(self, recipe):
        """
        Executa a receita para baixar o arquivo XLS da jurisprudência com repercussão geral do STF.
        """
        self.logger.info(f"Iniciando rotina de exportação para: {recipe['SITE']}")
        print(f"\n[{threading.current_thread().name}] INICIANDO: {recipe['SITE']}")
        
        try:
            for f in glob.glob(os.path.join(self.download_dir, "*.xls")):
                os.remove(f)
            
            self.driver.get(recipe['URL'])
            
            cb_com_rg = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Checkbox ComRG'], element_name="Checkbox 'ComRG'")
            if not cb_com_rg.is_selected():
                self.driver.execute_script("arguments[0].click();", cb_com_rg)
                
            btn_pesquisar = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Botão pesquisar'], element_name="Botão 'Pesquisar'")
            self.driver.execute_script("arguments[0].click();", btn_pesquisar)
            self.logger.info("Botão 'Pesquisar' clicado via JavaScript.")

            btn_exportar = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Botão exportar'], element_name="Botão 'Exportar Dados'", timeout=20)
            self.driver.execute_script("arguments[0].scrollIntoView(true);", btn_exportar)
            self.driver.execute_script("arguments[0].click();", btn_exportar)
            self.logger.info("Botão 'Exportar Dados' clicado via JavaScript.")

            downloaded_file = self.wait_for_download_complete(extension=".xls")
            if not downloaded_file:
                raise Exception("Download do arquivo XLS falhou ou demorou demais.")
                
            dados_json = self.convert_xls_to_json(downloaded_file)
            nome_arquivo = self.save_data(recipe['SITE'], dados_json)

            print(f"\n--- RELATÓRIO DA EXPORTAÇÃO: {recipe['SITE']} ---")
            print(f"Arquivo XLS baixado: {os.path.basename(downloaded_file)}")
            print(f"Registros convertidos: {len(dados_json)}")
            print(f"Arquivo JSON salvo em: {nome_arquivo}")

            return dados_json
        except Exception as e:
            self.logger.error(f"Erro na execução da rotina para {recipe['SITE']}: {e}", exc_info=True)
            raise

    def execute_sumulas_vinculantes(self, recipe):
        """
        Executa a receita para coletar Súmulas Vinculantes por todos os ramos do direito.
        """
        self.logger.info(f"Iniciando: {recipe['SITE']}")
        print(f"\n[{threading.current_thread().name}] INICIANDO: {recipe['SITE']}")
        
        todos_dados_coletados = []
        
        try:
            self.driver.get(recipe['URL'])
            
            dropdown_element = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Dropdown ramo'], element_name="Dropdown Ramo do Direito")
            select = Select(dropdown_element)
            opcoes = [opt.text for opt in select.options if opt.get_attribute("value") != ""]

            for ramo_direito in opcoes:
                print(f"\n--- Coletando Súmulas para o Ramo do Direito: {ramo_direito} ---")
                self.logger.info(f"Selecionando '{ramo_direito}' no dropdown.")
                
                dropdown_element = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Dropdown ramo'])
                select = Select(dropdown_element)
                select.select_by_visible_text(ramo_direito)
                
                botao_pesquisar = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Botão pesquisar'])
                self.driver.execute_script("arguments[0].click();", botao_pesquisar)
                self.logger.info("Botão 'Pesquisar' clicado.")
                time.sleep(3) 
                
                try:
                    container = self.wait_for_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Container resultados'], timeout=5)
                    itens = container.find_elements(By.CSS_SELECTOR, recipe['ELEMENTOS']['Itens lista'])
                    
                    if not itens:
                        self.logger.info(f"Nenhuma súmula encontrada para '{ramo_direito}'.")
                        continue
                        
                    self.logger.info(f"Encontradas {len(itens)} súmulas para '{ramo_direito}'.")

                    for i, item in enumerate(itens, 1):
                        numero, resumo, link = "", "", ""
                        try:
                            # Extrai o número e o link
                            try:
                                numero_element = item.find_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Número súmula'])
                                # CORREÇÃO: Usa JavaScript para uma extração de texto mais confiável
                                numero = self.driver.execute_script("return arguments[0].innerText;", numero_element).strip()
                                link = numero_element.get_attribute('href')
                            except NoSuchElementException:
                                self.logger.warning(f"Não foi possível encontrar o NÚMERO da súmula no item {i} para '{ramo_direito}'.")

                            # Extrai o resumo
                            try:
                                resumo_element = item.find_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Resumo súmula'])
                                # CORREÇÃO: Usa JavaScript para uma extração de texto mais confiável
                                resumo = self.driver.execute_script("return arguments[0].innerText;", resumo_element).strip()
                            except NoSuchElementException:
                                self.logger.warning(f"Não foi possível encontrar o RESUMO da súmula no item {i} para '{ramo_direito}'.")
                            
                            if numero:
                                dados_sumula = {
                                    "ramo_direito": ramo_direito,
                                    "numero": numero,
                                    "resumo": resumo,
                                    "link": link
                                }
                                todos_dados_coletados.append(dados_sumula)
                                self.logger.info(f"Coletado: {numero} ({ramo_direito})")
                            else:
                                self.logger.error(f"Item {i} para '{ramo_direito}' foi pulado por não ter um número de súmula (extração falhou).")

                        except Exception as e_item:
                            self.logger.error(f"Erro inesperado ao processar o item de súmula {i} para '{ramo_direito}': {e_item}")

                except (NoSuchElementException, TimeoutException):
                    self.logger.info(f"Nenhum container de resultado encontrado para '{ramo_direito}'. Prosseguindo.")
                    continue
            
            nome_arquivo = self.save_data(recipe['SITE'], todos_dados_coletados)
            print(f"\n--- RELATÓRIO FINAL: {recipe['SITE']} ---")
            print(f"Total de Súmulas coletadas (todos os ramos): {len(todos_dados_coletados)}")
            print(f"Arquivo JSON salvo em: {nome_arquivo}")

            return todos_dados_coletados

        except Exception as e:
            self.logger.error(f"Erro na execução da rotina para {recipe['SITE']}: {e}", exc_info=True)
            raise

    def execute_scraping_recipe(self, recipe):
        """
        Direciona a execução para a função correta com base no nome do site na receita.
        """
        site = recipe["SITE"]
        if "Súmulas Vinculantes" in site:
            return self.execute_sumulas_vinculantes(recipe)
        elif "Jurisprudência Repercussão Geral" in site:
            return self.execute_jurisprudencia_repercussao(recipe)
        elif "STJ - IACs" in site or "STJ - Repetitivos" in site:
            return self.execute_stj_search(recipe)
        else:
            self.logger.warning(f"Nenhuma função de execução encontrada para a receita: {site}")
            return []

    def save_data(self, site_name, data):
        """
        Salva os dados coletados em um arquivo JSON.
        """
        filename = f"dados_{site_name.replace(' ', '_').lower()}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        self.logger.info(f"Dados salvos com sucesso em: {filename}")
        return filename

    def close(self):
        """
        Fecha o navegador sem pedir confirmação.
        """
        if self.driver:
            self.driver.quit()
            self.logger.info("Navegador fechado.")

# --- DEFINIÇÃO DAS RECEITAS DE SCRAPING ---

JURISPRUDENCIA_REPERCUSSAO_RECIPE = {
    "SITE": "STF - Jurisprudência Repercussão Geral",
    "URL": "https://portal.stf.jus.br/jurisprudenciaRepercussao/pesquisarProcesso.asp",
    "OBJETIVO": "Exportar dados via XLS e converter para JSON",
    "ELEMENTOS": {
        "Checkbox ComRG": "#tipoComRG",
        "Botão pesquisar": "#botao-pesquisar",
        "Botão exportar": "#btn-exportar-dados"
    }
}

IACS_RECIPE = {
    "SITE": "STJ - IACs",
    "URL": "https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp",
    "OBJETIVO": "Coletar Todas as IACs",
    "ELEMENTOS": {
        "Checkbox tipo": "input[name='tipo_pesquisa'][value='I']",
        "Botão pesquisar": "input[type='submit'][value='Pesquisar']",
        "Dropdown quantidade": "#quantidadeResultadosPorPagina",
    }
}

REPETITIVOS_RECIPE = {
    "SITE": "STJ - Repetitivos",
    "URL": "https://processo.stj.jus.br/repetitivos/temas_repetitivos/pesquisa.jsp",
    "OBJETIVO": "Coletar Todos os Temas Repetitivos",
    "ELEMENTOS": {
        "Checkbox tipo": "input[name='tipo_pesquisa'][value='T']",
        "Botão pesquisar": "input[type='submit'][value='Pesquisar']",
        "Dropdown quantidade": "#quantidadeResultadosPorPagina",
    }
}

SUMULAS_VINCULANTES_RECIPE = {
    "SITE": "STF - Súmulas Vinculantes",
    "URL": "https://portal.stf.jus.br/jurisprudencia/aplicacaosumula.asp",
    "OBJETIVO": "Coletar todas as súmulas vinculantes por ramo do direito",
    "ELEMENTOS": {
        "Dropdown ramo": "#ramo-direito",
        "Botão pesquisar": "#botao-pesquisar",
        "Container resultados": "#resultado-sumulas-vinc",
        "Itens lista": ".sumula-lista",
        "Número súmula": ".sumula-id a",
        "Resumo súmula": ".sumula-resumo a"
    }
}

def run_recipe_worker(recipe):
    """
    Função 'worker' que encapsula a lógica para executar uma única receita em um thread.
    Cria e destrói sua própria instância do Scraper para garantir o isolamento.
    """
    scraper = None
    try:
        scraper = ModularScraper()
        dados = scraper.execute_scraping_recipe(recipe)
        print(f"\n[Thread Concluído] Processo finalizado para {recipe['SITE']}!")
        if dados is not None:
            print(f"[Thread Concluído] Total de registros para {recipe['SITE']}: {len(dados)}")
    except Exception as e:
        logging.error(f"[Thread Erro] Ocorreu um erro crítico no processo para '{recipe['SITE']}': {e}", exc_info=True)
        print(f"\n[Thread Erro] FALHA NO PROCESSO para '{recipe['SITE']}': {e}")
    finally:
        if scraper:
            scraper.close()

def main():
    """
    Função principal que orquestra a execução paralela do scraper usando threads.
    """
    receitas = [
        JURISPRUDENCIA_REPERCUSSAO_RECIPE,
        IACS_RECIPE,
        REPETITIVOS_RECIPE,
        SUMULAS_VINCULANTES_RECIPE
    ]
    
    threads = []
    
    # Cria diretório de downloads uma vez no início
    download_dir = os.path.join(os.getcwd(), "downloads")
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)
    print(f"Diretório de downloads garantido em: {download_dir}")

    print("\nIniciando a execução paralela das receitas de scraping...")
    
    for receita in receitas:
        thread_name = receita['SITE'].replace(' ', '-')
        thread = threading.Thread(target=run_recipe_worker, args=(receita,), name=thread_name)
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()
        
    print("\n\nTodos os processos de scraping foram concluídos.")

if __name__ == "__main__":
    main()

