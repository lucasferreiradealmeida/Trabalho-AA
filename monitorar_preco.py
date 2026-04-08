"""
Assistente de Lances para Leilões Automáticos.
Este módulo monitora o preço de um item em uma página web e notifica
um sistema público (Anotepad/DemoQA) quando há alteração no valor.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import WebDriverException, NoSuchElementException
import time

def validar_usuario():
    """
    Solicita e valida o nome do usuário.
    
    Regras:
        - Deve conter apenas letras (sem números ou caracteres especiais).
        - Deve ter no mínimo 3 caracteres.
        
    Returns:
        str: Nome validado do usuário.
    """
    while True:
        nome = input("Digite seu nome (apenas letras, mín 3 caracteres): ").strip()
        if len(nome) >= 3 and nome.isalpha():
            print(f"[LOG SISTEMA] Usuário '{nome}' registrado com sucesso.\n")
            return nome
        else:
            print("[ERRO] Nome inválido. Não use espaços, números ou caracteres especiais.\n")

def validar_url():
    """
    Solicita e valida a URL do leilão informada pelo usuário.
    
    Regras:
        - Deve obrigatoriamente iniciar com http://, https:// ou file://
        
    Returns:
        str: URL validada.
    """
    while True:
        url = input("Digite a URL da página do leilão: ").strip()
        if url.startswith(("http://", "https://", "file://")):
            return url
        else:
            print("[ERRO] URL inválida. Deve começar com http://, https:// ou file://\n")

def notificar_sistema_publico(driver, preco_antigo, preco_atual):
    """
    Interage com uma página pública de terceiros para registrar a mudança de preços.
    
    Abre uma nova aba, acessa o sistema de teste (DemoQA), preenche o título 
    e o corpo da mensagem com os valores antigo e novo, clica no botão de 
    envio e retorna para a aba original de monitoramento.
    
    Args:
        driver (webdriver): A instância atual do navegador Selenium.
        preco_antigo (str): O último valor lido antes da mudança.
        preco_atual (str): O novo valor recém-identificado.
    """
    print("\n[LOG SISTEMA] Abrindo o sistema público (DemoQA) para registrar o alerta...")
    
    driver.execute_script("window.open('https://demoqa.com/text-box', '_blank');")
    driver.switch_to.window(driver.window_handles[1]) 
    
    try:
        time.sleep(3)
        print("[LOG] Inserindo o texto informando o valor antigo e o novo...")
        
        campo_nome = driver.find_element(By.ID, "userName")
        campo_nome.send_keys("ALERTA DE LEILÃO")
        
        campo_mensagem = driver.find_element(By.ID, "currentAddress")
        mensagem = f"Atenção!\nO valor antigo era: R$ {preco_antigo}\nO novo valor é: R$ {preco_atual}"
        campo_mensagem.send_keys(mensagem)
        time.sleep(1)
        
        btn_enviar = driver.find_element(By.ID, "submit")
        driver.execute_script("arguments[0].scrollIntoView(true);", btn_enviar)
        time.sleep(1)
        
        print("[LOG] Clicando no botão de Enviar...")
        btn_enviar.click()
        
        print("[LOG SISTEMA] Notificação registrada com sucesso no site público!")
        time.sleep(4) 
        
    except Exception as e:
        print(f"[ERRO] Falha ao tentar preencher o sistema público: {e}")
        
    finally:
        driver.close()
        driver.switch_to.window(driver.window_handles[0])
        print("[LOG SISTEMA] Voltando a monitorar o leilão...\n")

def monitorar_preco(url_leilao, xpath_elemento, intervalo_segundos):
    """
    Realiza o web scraping e o monitoramento contínuo do elemento alvo.
    
    Abre a página solicitada e verifica o valor a cada X segundos.
    Caso o elemento mude de valor, dispara a função de notificação pública.
    Trata erros de elemento não encontrado ou falhas de carregamento para
    impedir que o sistema trave (Complexidade de Tempo: O(1) por ciclo).
    
    Args:
        url_leilao (str): Endereço web a ser monitorado.
        xpath_elemento (str): Caminho XPath do elemento HTML que contém o preço.
        intervalo_segundos (int): Tempo de pausa entre as verificações.
    """
    print("\n[LOG SISTEMA] Iniciando o robô do Selenium...")
    driver = webdriver.Chrome() 
    
    try:
        print(f"[LOG] Acessando a URL: {url_leilao}")
        driver.get(url_leilao)
        print(f"[LOG] Monitorando o elemento utilizando o XPath: {xpath_elemento}")
        
        preco_antigo = None
        
        while True:
            try:
                elemento = driver.find_element(By.XPATH, xpath_elemento)
                preco_atual = elemento.text
                
                if preco_antigo is None:
                    preco_antigo = preco_atual
                    print(f"[LOG] Preço inicial capturado: {preco_atual}")
                
                elif preco_atual != preco_antigo:
                    print(f"[ALERTA] Mudança detectada! Valor antigo: {preco_antigo} | Valor novo: {preco_atual}")
                    notificar_sistema_publico(driver, preco_antigo, preco_atual)
                    preco_antigo = preco_atual 
                
                time.sleep(intervalo_segundos)
                
            except NoSuchElementException:
                print(f"[ERRO CRÍTICO] Elemento não encontrado com o XPath: {xpath_elemento}")
                break
            
    except WebDriverException:
        print(f"[ERRO CRÍTICO] Falha ao carregar a página.")
    finally:
        driver.quit()
        print("[LOG SISTEMA] Navegador fechado.")

if __name__ == "__main__":
    print("=== ASSISTENTE DE LANCES DE LEILÃO ===")
    usuario_atual = validar_usuario()
    
    url_input = validar_url()
    xpath_input = input("Digite o XPath do elemento de preço: ").strip()
    
    try:
        intervalo_input = int(input("Intervalo de checagem (em segundos): ").strip())
    except ValueError:
        print("[AVISO] Número inválido. Usando 5 segundos como padrão.")
        intervalo_input = 5
    
    monitorar_preco(url_input, xpath_input, intervalo_input)


# === ANOTAÇÕES PARA TESTE ===
# URL de teste local: file:///C:/Users/lucas.almeida/Documents/Trabalho%20AA/leilao.html
# XPath do preço: //*[@id='preco']