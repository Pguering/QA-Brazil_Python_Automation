from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait

import helpers


class UrbanRoutesPage:
    # Rota
    FROM_FIELD = (By.ID, 'from')
    TO_FIELD = (By.ID, 'to')
    CALL_TAXI_BUTTON = (By.XPATH, '//button[text()="Chamar um táxi"]')

    # Plano
    COMFORT_PLAN = (By.XPATH, '//div[@class="tcard-title" and text()="Comfort"]')
    SELECTED_PLAN = (By.XPATH, '//div[@class="tcard active"]//div[@class="tcard-title"]')

    # Telefone
    PHONE_BUTTON = (By.CLASS_NAME, 'np-button')
    PHONE_TEXT = (By.CLASS_NAME, 'np-text')
    PHONE_FIELD = (By.ID, 'phone')
    NEXT_BUTTON = (By.XPATH, '//button[text()="Próximo"]')
    SMS_CODE_FIELD = (By.XPATH, '//input[@id="code" and @class="input"]')
    CONFIRM_BUTTON = (By.XPATH, '//button[text()="Confirmar"]')

    # Cartão
    PAYMENT_BUTTON = (By.CLASS_NAME, 'pp-button')
    PAYMENT_METHOD_TEXT = (By.CLASS_NAME, 'pp-value-text')
    ADD_CARD_OPTION = (By.XPATH, '//div[@class="pp-title" and text()="Adicionar cartão"]')
    CARD_NUMBER_FIELD = (By.ID, 'number')
    CARD_CODE_FIELD = (By.XPATH, '//input[@id="code" and @class="card-input"]')
    ADD_CARD_BUTTON = (By.XPATH, '//div[@class="pp-buttons"]/button[text()="Adicionar"]')
    CLOSE_PAYMENT_BUTTON = (By.XPATH, '//div[text()="Método de pagamento"]/../button[contains(@class, "section-close")]')

    # Comentário e requisitos do pedido
    COMMENT_FIELD = (By.ID, 'comment')
    BLANKET_SWITCH = (By.XPATH, '//div[text()="Cobertor e lençóis"]/..//span[@class="slider round"]')
    BLANKET_CHECKBOX = (By.XPATH, '//div[text()="Cobertor e lençóis"]/..//input')
    ICE_CREAM_PLUS = (By.XPATH, '//div[text()="Sorvete"]/..//div[@class="counter-plus"]')
    ICE_CREAM_COUNTER = (By.XPATH, '//div[text()="Sorvete"]/..//div[@class="counter-value"]')

    # Pedido
    ORDER_BUTTON = (By.CLASS_NAME, 'smart-button')
    CAR_SEARCH_TITLE = (By.XPATH, '//div[@class="order-header-title" and text()="Buscar carro"]')

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    # Esperas reutilizadas pelos outros métodos
    def find_visible(self, locator):
        return self.wait.until(expected_conditions.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(expected_conditions.element_to_be_clickable(locator)).click()

    # Rota
    def set_route(self, address_from, address_to):
        self.find_visible(self.FROM_FIELD).send_keys(address_from)
        self.find_visible(self.TO_FIELD).send_keys(address_to)

    def get_from(self):
        return self.find_visible(self.FROM_FIELD).get_attribute('value')

    def get_to(self):
        return self.find_visible(self.TO_FIELD).get_attribute('value')

    # Plano
    def get_selected_plan(self):
        return self.find_visible(self.SELECTED_PLAN).text

    def select_comfort_plan(self):
        self.click(self.CALL_TAXI_BUTTON)
        # Só clica se o plano Comfort ainda não estiver selecionado
        if self.get_selected_plan() != self.find_visible(self.COMFORT_PLAN).text:
            self.click(self.COMFORT_PLAN)

    # Telefone
    def fill_phone_number(self, phone_number):
        self.click(self.PHONE_BUTTON)
        self.find_visible(self.PHONE_FIELD).send_keys(phone_number)
        self.click(self.NEXT_BUTTON)
        # O campo do SMS aparece depois de o código ser pedido
        code_field = self.find_visible(self.SMS_CODE_FIELD)
        code_field.send_keys(helpers.retrieve_phone_code(self.driver))
        self.click(self.CONFIRM_BUTTON)
        self.wait.until(expected_conditions.invisibility_of_element_located(self.CONFIRM_BUTTON))

    def get_phone_number(self):
        return self.find_visible(self.PHONE_TEXT).text

    # Cartão
    def fill_card(self, card_number, card_code):
        self.click(self.PAYMENT_BUTTON)
        self.click(self.ADD_CARD_OPTION)
        self.find_visible(self.CARD_NUMBER_FIELD).send_keys(card_number)
        # O TAB tira o foco do campo e ativa o botão Adicionar
        self.find_visible(self.CARD_CODE_FIELD).send_keys(card_code, Keys.TAB)
        self.click(self.ADD_CARD_BUTTON)
        self.click(self.CLOSE_PAYMENT_BUTTON)

    def get_payment_method(self):
        return self.find_visible(self.PAYMENT_METHOD_TEXT).text

    # Comentário
    def write_comment(self, message):
        self.find_visible(self.COMMENT_FIELD).send_keys(message)

    def get_comment(self):
        return self.find_visible(self.COMMENT_FIELD).get_attribute('value')

    # Cobertor e lençóis
    def order_blanket_and_handkerchiefs(self):
        self.click(self.BLANKET_SWITCH)

    def is_blanket_selected(self):
        return self.driver.find_element(*self.BLANKET_CHECKBOX).is_selected()

    # Sorvetes
    def order_ice_creams(self, quantity):
        for _ in range(quantity):
            self.click(self.ICE_CREAM_PLUS)

    def get_ice_cream_quantity(self):
        return int(self.find_visible(self.ICE_CREAM_COUNTER).text)

    # Pedido
    def order_taxi(self):
        self.click(self.ORDER_BUTTON)

    def get_order_title(self):
        # A janela abre com outro texto, por isso espera pelo título da busca
        return self.find_visible(self.CAR_SEARCH_TITLE).text
