from .strategy import Strategy
import ctypes
import keyboard
import time

user32 = ctypes.WinDLL('user32', use_last_error=True)

KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_KEYUP = 0x0002
MAPVK_VK_TO_VSC = 0

try:
    hkl = user32.LoadKeyboardLayoutW("00000409", 1)
    user32.ActivateKeyboardLayout(hkl, 0)
except Exception as e:
    print(f"Не удалось установить раскладку: {e}")


class WindowsStrategy(Strategy):
    VK_CODES = {
        'up': 0x26, 'down': 0x28, 'left': 0x25, 'right': 0x27,
        'enter': 0x0D, 'esc': 0x1B, 'space': 0x20, 'tab': 0x09,
        'backspace': 0x08, 'delete': 0x2E, 'insert': 0x2D,
        'home': 0x24, 'end': 0x23, 'pageup': 0x21, 'pagedown': 0x22,
        'f1': 0x70, 'f2': 0x71, 'f3': 0x72, 'f4': 0x73,
        'f5': 0x74, 'f6': 0x75, 'f7': 0x76, 'f8': 0x77,
        'f9': 0x78, 'f10': 0x79, 'f11': 0x7A, 'f12': 0x7B,
    }

    KEY_MAPPING = {
        'ctrl': 'ctrl', 'control': 'ctrl',
        'shift': 'shift', 'alt': 'alt',
        'return': 'enter', 'spacebar': 'space',
        'escape': 'esc', 'del': 'delete', 'ins': 'insert',
        'arrowup': 'up', 'arrowdown': 'down',
        'arrowleft': 'left', 'arrowright': 'right',
        'win': 'win', 'windows': 'win', 'cmd': 'win', 'command': 'win',
        'capslock': 'caps lock', 'numlock': 'num lock',
        'scrolllock': 'scroll lock', 'printscreen': 'print screen',
        'prtsc': 'print screen', 'pause': 'pause', 'break': 'pause',
        'context': 'menu',
    }
    
    def __init__(self):
        super().__init__()
    
    def _normalize_key_name(self, name: str) -> str:
        if not name: return ""
        name_lower = name.lower()
        
        if name_lower in self.KEY_MAPPING:
            return self.KEY_MAPPING[name_lower]
        
        if len(name) == 1:
            ru_to_en = {
                'й': 'q', 'ц': 'w', 'у': 'e', 'к': 'r', 'е': 't', 'н': 'y', 'г': 'u', 
                'ш': 'i', 'щ': 'o', 'з': 'p', 'х': '[', 'ъ': ']', 'ф': 'a', 'ы': 's', 
                'в': 'd', 'а': 'f', 'п': 'g', 'р': 'h', 'о': 'j', 'л': 'k', 'д': 'l', 
                'ж': ';', 'э': "'", 'я': 'z', 'ч': 'x', 'с': 'c', 'м': 'v', 'и': 'b', 
                'т': 'n', 'ь': 'm', 'б': ',', 'ю': '.', 'ё': '`',
                'Й': 'q', 'Ц': 'w', 'У': 'e', 'К': 'r', 'Е': 't', 'Н': 'y', 'Г': 'u',
                'Ш': 'i', 'Щ': 'o', 'З': 'p', 'Х': '[', 'Ъ': ']', 'Ф': 'a', 'Ы': 's',
                'В': 'd', 'А': 'f', 'П': 'g', 'Р': 'h', 'О': 'j', 'Л': 'k', 'Д': 'l',
                'Ж': ';', 'Э': "'", 'Я': 'z', 'Ч': 'x', 'С': 'c', 'М': 'v', 'И': 'b',
                'Т': 'n', 'Ь': 'm', 'Б': ',', 'Ю': '.', 'Ё': '`'
            }
            return ru_to_en.get(name, name)
        
        if name_lower.startswith('numpad'):
            return name_lower.replace('numpad', 'numpad ')
            
        return name

    def _get_scan_code(self, vk_code):
        """Получает скан-код для виртуального кода клавиши"""
        return user32.MapVirtualKeyW(vk_code, MAPVK_VK_TO_VSC)

    def _win_api_press(self, vk_code, is_up=False):
        """Вызов keybd_event с правильным скан-кодом"""
        scan_code = self._get_scan_code(vk_code)
        flags = KEYEVENTF_EXTENDEDKEY
        if is_up:
            flags |= KEYEVENTF_KEYUP
        
        # Передаем скан-код вместо 0
        user32.keybd_event(vk_code, scan_code, flags, 0)

    def press_button_down_by_name(self, name: str) -> None:
        try:
            normalized_name = self._normalize_key_name(name)
            if not normalized_name: return

            if normalized_name in self.VK_CODES:
                self._win_api_press(self.VK_CODES[normalized_name], is_up=False)
                print(f"[WinAPI] DOWN: {name} -> {normalized_name}")
            else:
                keyboard.press(normalized_name)
                
        except Exception as e:
            print(f"Error down: {e}")

    def press_button_up_by_name(self, name: str) -> None:
        try:
            normalized_name = self._normalize_key_name(name)
            if not normalized_name: return

            if normalized_name in self.VK_CODES:
                self._win_api_press(self.VK_CODES[normalized_name], is_up=True)
                print(f"[WinAPI] UP: {name} -> {normalized_name}")
            else:
                keyboard.release(normalized_name)
                
        except Exception as e:
            print(f"Error up: {e}")
    
    def press_button_by_name(self, name: str, delay: float = 0.1) -> None:
        self.press_button_down_by_name(name)
        time.sleep(delay)
        self.press_button_up_by_name(name)
    
    def press_hotkey(self, *keys: str, delay: float = 0.1) -> None:
        try:
            normalized_keys = [self._normalize_key_name(k) for k in keys if self._normalize_key_name(k)]
            if normalized_keys:
                keyboard.press(*normalized_keys)
                time.sleep(delay)
                keyboard.release(*normalized_keys)
        except Exception as e:
            print(f"Error hotkey: {e}")

    def write_text(self, text: str, delay: float = 0.01) -> None:
        try:
            for char in text:
                keyboard.write(char)
                time.sleep(delay)
        except Exception as e:
            print(f"Error write: {e}")