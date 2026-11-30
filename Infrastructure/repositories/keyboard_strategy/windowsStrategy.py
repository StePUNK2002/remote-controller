from .strategy import Strategy
import ctypes
import keyboard
import time

# Устанавливаем английскую раскладку при импорте
try:
    hkl = ctypes.windll.user32.LoadKeyboardLayoutW("00000409", 1)
    ctypes.windll.user32.ActivateKeyboardLayout(hkl, 0)
except Exception as e:
    print(f"Не удалось установить английскую раскладку: {e}")

class WindowsStrategy(Strategy):
    # Словарь для маппинга имен клавиш к правильному формату keyboard
    KEY_MAPPING = {
        'ctrl': 'ctrl',
        'control': 'ctrl',
        'shift': 'shift',
        'alt': 'alt',
        'enter': 'enter',
        'return': 'enter',
        'space': 'space',
        'spacebar': 'space',
        'esc': 'esc',
        'escape': 'esc',
        'tab': 'tab',
        'backspace': 'backspace',
        'delete': 'delete',
        'del': 'delete',
        'insert': 'insert',
        'ins': 'insert',
        'home': 'home',
        'end': 'end',
        'pageup': 'page up',
        'pagedown': 'page down',
        'up': 'up',
        'down': 'down',
        'left': 'left',
        'right': 'right',
        # Маппинг стрелок из JS (event.key)
        'arrowup': 'up',
        'arrowdown': 'down',
        'arrowleft': 'left',
        'arrowright': 'right',
        'f1': 'f1',
        'f2': 'f2',
        'f3': 'f3',
        'f4': 'f4',
        'f5': 'f5',
        'f6': 'f6',
        'f7': 'f7',
        'f8': 'f8',
        'f9': 'f9',
        'f10': 'f10',
        'f11': 'f11',
        'f12': 'f12',
        'win': 'win',
        'windows': 'win',
        'cmd': 'cmd',
        'command': 'cmd',
        'capslock': 'caps lock',
        'numlock': 'num lock',
        'scrolllock': 'scroll lock',
        'printscreen': 'print screen',
        'prtsc': 'print screen',
        'pause': 'pause',
        'break': 'pause',
        'context': 'menu',  # клавиша контекстного меню
    }
    
    def __init__(self):
        super().__init__()
        self._ensure_english_layout()
    
    def _ensure_english_layout(self):
        """Дополнительная проверка английской раскладки"""
        try:
            current_layout = ctypes.windll.user32.GetKeyboardLayout(0)
            if current_layout != 0x409:
                hkl = ctypes.windll.user32.LoadKeyboardLayoutW("00000409", 1)
                ctypes.windll.user32.ActivateKeyboardLayout(hkl, 0)
                print("Английская раскладка активирована")
        except Exception as e:
            print(f"Ошибка при проверке раскладки: {e}")
    
    def _normalize_key_name(self, name: str) -> str:
        """Нормализует имя клавиши для библиотеки keyboard"""
        if not name:
            return ""

        # 1. Проверяем специальные клавиши (регистронезависимо)
        # Например: ArrowUp -> arrowup -> up
        name_lower = name.lower()
        if name_lower in self.KEY_MAPPING:
            return self.KEY_MAPPING[name_lower]
        
        # 2. Обработка русских символов и одиночных знаков
        if len(name) == 1:
            russian_to_english = {
                'й': 'q', 'ц': 'w', 'у': 'e', 'к': 'r', 'е': 't', 'н': 'y', 'г': 'u', 
                'ш': 'i', 'щ': 'o', 'з': 'p', 'х': '[', 'ъ': ']', 'ф': 'a', 'ы': 's', 
                'в': 'd', 'а': 'f', 'п': 'g', 'р': 'h', 'о': 'j', 'л': 'k', 'д': 'l', 
                'ж': ';', 'э': "'", 'я': 'z', 'ч': 'x', 'с': 'c', 'м': 'v', 'и': 'b', 
                'т': 'n', 'ь': 'm', 'б': ',', 'ю': '.',
                'ё': '`',
                # Заглавные буквы
                'Й': 'q', 'Ц': 'w', 'У': 'e', 'К': 'r', 'Е': 't', 'Н': 'y', 'Г': 'u',
                'Ш': 'i', 'Щ': 'o', 'З': 'p', 'Х': '[', 'Ъ': ']', 'Ф': 'a', 'Ы': 's',
                'В': 'd', 'А': 'f', 'П': 'g', 'Р': 'h', 'О': 'j', 'Л': 'k', 'Д': 'l',
                'Ж': ';', 'Э': "'", 'Я': 'z', 'Ч': 'x', 'С': 'c', 'М': 'v', 'И': 'b',
                'Т': 'n', 'Ь': 'm', 'Б': ',', 'Ю': '.',
                'Ё': '`'
            }
            # Если это русская буква, меняем на английскую. Иначе возвращаем как есть (цифры, знаки препинания)
            return russian_to_english.get(name, name)
        
        # 3. Обработка Numpad (если пришло что-то вроде Numpad0)
        if name_lower.startswith('numpad'):
            # keyboard library понимает 'numpad 0', 'numpad enter' и т.д.
            # Но часто проще использовать просто цифры или enter, если они не конфликтуют
            # Оставляем как есть, библиотека keyboard обычно понимает 'numpad 0'
            return name_lower.replace('numpad', 'numpad ')
            
        # 4. Возвращаем как есть для остальных случаев (например, обычные буквы a-z)
        return name
    
    def press_button_down_by_name(self, name: str) -> None:
        """Нажимает клавишу (удерживает)"""
        try:
            normalized_name = self._normalize_key_name(name)
            if normalized_name:
                keyboard.press(normalized_name)
                print(f"Клавиша нажата: '{name}' -> '{normalized_name}'")
        except Exception as e:
            print(f"Ошибка при нажатии клавиши '{name}': {e}")
            raise
    
    def press_button_up_by_name(self, name: str) -> None:
        """Отпускает клавишу"""
        try:
            normalized_name = self._normalize_key_name(name)
            if normalized_name:
                keyboard.release(normalized_name)
                print(f"Клавиша отпущена: '{name}' -> '{normalized_name}'")
        except Exception as e:
            print(f"Ошибка при отпускании клавиши '{name}': {e}")
            raise
    
    def press_button_by_name(self, name: str, delay: float = 0.1) -> None:
        """Нажимает и отпускает клавишу с задержкой"""
        self.press_button_down_by_name(name)
        time.sleep(delay)
        self.press_button_up_by_name(name)
    
    def press_hotkey(self, *keys: str, delay: float = 0.1) -> None:
        """Нажимает комбинацию клавиш (горячие клавиши)"""
        try:
            normalized_keys = [self._normalize_key_name(k) for k in keys if self._normalize_key_name(k)]
            if normalized_keys:
                keyboard.press(*normalized_keys)
                time.sleep(delay)
                keyboard.release(*normalized_keys)
                print(f"Горячая клавиша нажата: {'+'.join(keys)}")
        except Exception as e:
            print(f"Ошибка при нажатии горячей клавиши {'+'.join(keys)}: {e}")
            raise
    
    def write_text(self, text: str, delay: float = 0.01) -> None:
        """Печатает текст с задержкой между символами"""
        try:
            self._ensure_english_layout()
            for char in text:
                keyboard.write(char)
                time.sleep(delay)
            print(f"Текст напечатан: '{text}'")
        except Exception as e:
            print(f"Ошибка при печати текста: {e}")
            raise