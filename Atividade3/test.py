import time
import logging
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class ModularScraper:
    def __init__(self):
        self.setup_logging()
        self.driver = self.setup_visual_driver()
        self.collected_data = {}
        
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler('scraping.log'), logging.StreamHandler()]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_visual_driver(self):
        """Configura navegador VISÍVEL"""
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        driver = webdriver.Chrome(options=chrome_options)
        self.logger.info("🖥️ Navegador visual iniciado")
        return driver
    
    def wait_for_element(self, by, value, timeout=10, element_name="Elemento"):
        self.logger.info(f"👀 Buscando: {element_name}")
        element = WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, value))
        )
        self.logger.info(f"✅ Encontrado: {element_name}")
        return element
    
    def highlight_element(self, element, duration=1):
        """Destaca elemento para visualização"""
        self.driver.execute_script(
            "arguments[0].style.border='3px solid red'", element
        )
        time.sleep(duration)
        self.driver.execute_script(
            "arguments[0].style.border=''", element
        )
    
    def execute_sumulas_vinculantes(self, recipe):
        """Executa a receita específica para Súmulas Vinculantes"""
        self.logger.info(f"🎯 Iniciando: {recipe['SITE']}")
        print(f"\n{'='*60}")
        print(f"INICIANDO: {recipe['SITE']}")
        print(f"{'='*60}")
        
        try:
            # Passo 1: Navegar para URL
            self.driver.get(recipe['URL'])
            time.sleep(3)
            
            # Passo 2: Selecionar Administrativo no dropdown
            self.logger.info("📝 Selecionando 'Administrativo' no dropdown")
            dropdown = self.wait_for_element(
                By.CSS_SELECTOR, 
                recipe['ELEMENTOS']['Dropdown ramo'],
                element_name="Dropdown ramo do direito"
            )
            self.highlight_element(dropdown)
            
            select = Select(dropdown)
            select.select_by_visible_text("Administrativo")
            self.logger.info("✅ 'Administrativo' selecionado")
            
            # Passo 3: Clicar no botão Pesquisar
            self.logger.info("📝 Clicando no botão Pesquisar")
            botao = self.wait_for_element(
                By.CSS_SELECTOR,
                recipe['ELEMENTOS']['Botão pesquisar'],
                element_name="Botão Pesquisar"
            )
            self.highlight_element(botao, 2)
            botao.click()
            self.logger.info("✅ Botão pesquisar clicado")
            
            # Aguardar resultados
            time.sleep(5)
            
            # Passo 4: Coletar dados das súmulas vinculantes
            self.logger.info("📝 Coletando dados das súmulas vinculantes")
            container = self.wait_for_element(
                By.CSS_SELECTOR,
                recipe['ELEMENTOS']['Container resultados'],
                element_name="Container de resultados"
            )
            self.highlight_element(container)
            
            # Coletar todos os itens da lista
            itens = container.find_elements(By.CSS_SELECTOR, recipe['ELEMENTOS']['Itens lista'])
            self.logger.info(f"📊 Encontrados {len(itens)} súmulas vinculantes")
            
            dados_coletados = []
            
            for i, item in enumerate(itens, 1):
                try:
                    # Extrair número da súmula
                    numero_element = item.find_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Número súmula'])
                    numero = numero_element.text.strip()
                    
                    # Extrair resumo da súmula
                    resumo_element = item.find_element(By.CSS_SELECTOR, recipe['ELEMENTOS']['Resumo súmula'])
                    resumo = resumo_element.text.strip()
                    
                    # Extrair link (se disponível)
                    link = numero_element.get_attribute('href')
                    
                    dados_súmula = {
                        "indice": i,
                        "numero": numero,
                        "resumo": resumo,
                        "link": link
                    }
                    
                    dados_coletados.append(dados_súmula)
                    self.logger.info(f"📖 {i}. {numero}")
                    
                    # Destacar cada item brevemente
                    self.highlight_element(item, 0.5)
                    
                except Exception as e:
                    self.logger.error(f"❌ Erro ao processar súmula {i}: {e}")
                    continue
            
            # Salvar dados
            self.save_data(recipe['SITE'], dados_coletados)
            
            # Relatório final
            print(f"\n{'💎' * 20}")
            print("RESUMO DA COLETA:")
            print(f"{'💎' * 20}")
            print(f"✅ Súmulas coletadas: {len(dados_coletados)}")
            print(f"💾 Dados salvos em: dados_{recipe['SITE'].replace(' ', '_').lower()}.json")
            
            return dados_coletados
            
        except Exception as e:
            self.logger.error(f"❌ Erro durante o scraping: {e}")
            return []
    
    def execute_scraping_recipe(self, recipe):
        """
        Executa a receita apropriada baseada no nome do site
        """
        if "Súmulas Vinculantes" in recipe["SITE"]:
            return self.execute_sumulas_vinculantes(recipe)
        else:
            self.logger.warning(f"⚠️ Receita não implementada: {recipe['SITE']}")
            return []
    
    def save_data(self, site_name, data):
        """Salva dados coletados em JSON"""
        filename = f"dados_{site_name.replace(' ', '_').lower()}.json"
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self.logger.info(f"💾 Dados salvos: {filename}")
    
    def close(self):
        """Fecha o navegador"""
        input("\n🎯 Pressione ENTER para fechar o navegador...")
        self.driver.quit()
        self.logger.info("👋 Navegador fechado")

# RECEITA PARA SÚMULAS VINCULANTES
SUMULAS_VINCULANTES_RECIPE = {
    "SITE": "STF - Súmulas Vinculantes",
    "URL": "https://portal.stf.jus.br/jurisprudencia/aplicacaosumula.asp",
    "OBJETIVO": "Coletar todas as súmulas vinculantes e formatar em JSON",
    "PASSOS": [
        "Selecionar 'Administrativo' no dropdown de ramo do direito",
        "Clicar no botão Pesquisar",
        "Coletar dados da div resultado-sumulas-vinc",
        "Extrair número e resumo de cada súmula vinculante"
    ],
    "ELEMENTOS": {
        "Dropdown ramo": "#ramo-direito",
        "Botão pesquisar": "#botao-pesquisar",
        "Container resultados": "#resultado-sumulas-vinc",
        "Itens lista": ".sumula-lista",
        "Número súmula": ".sumula-id a",
        "Resumo súmula": ".sumula-resumo a"
    }
}

JURISPRUDENCIA_REPERCESSAO_RECIPE = {
    "SITE": "STF - Jurisprudência Repercussão Geral",
    "URL": "https://portal.stf.jus.br/jurisprudenciaRepercussao/pesquisarProcesso.asp",
    "OBJETIVO": "Exportar dados de jurisprudência com repercussão geral via XLS e converter para JSON",
    "PASSOS": [
        "Abrir o site de jurisprudência",
        "Marcar checkbox 'ComRG'", 
        "Clicar no botão Pesquisar",
        "Clicar no botão Exportar Dados para baixar XLS",
        "Converter arquivo XLS baixado para JSON"
    ],
    "ELEMENTOS": {
        "Checkbox ComRG": "#tipoComRG",
        "Botão pesquisar": "#botao-pesquisar", 
        "Botão exportar": "#btn-exportar-dados"
    }
}

def main():
    scraper = ModularScraper()
    
    try:
        # Executar a receita de Súmulas Vinculantes
        dados = scraper.execute_scraping_recipe(SUMULAS_VINCULANTES_RECIPE)
        
        print(f"\n🎉 Processo concluído!")
        print(f"📋 Total de súmulas coletadas: {len(dados)}")
        
    except Exception as e:
        scraper.logger.error(f"💥 Erro: {e}")
    finally:
        scraper.close()

if __name__ == "__main__":
    main()