# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Walaxy <wlx0414@foxmail.com>
import copy
import json
import math
import os

try:
    import BigWorld
except ImportError:
    BigWorld = None

try:
    import GUI
except ImportError:
    GUI = None

try:
    from gambiter import g_guiFlash
    import gambiter.flash as gambiter_flash_module
    from gambiter.flash import COMPONENT_TYPE
    _GUIFLASH_IMPORT_ERROR = None
except Exception as exc:
    _GUIFLASH_IMPORT_ERROR = repr(exc)
    g_guiFlash = None
    gambiter_flash_module = None
    COMPONENT_TYPE = None

try:
    from Avatar import PlayerAvatar
except ImportError:
    class PlayerAvatar(object):
        pass

try:
    from AvatarInputHandler import AvatarInputHandler
except ImportError:
    AvatarInputHandler = None

try:
    from gui import InputHandler
except ImportError:
    InputHandler = None

try:
    import Keys
except ImportError:
    Keys = None

try:
    from debug_utils import LOG_CURRENT_EXCEPTION, LOG_WARNING
except ImportError:
    def LOG_WARNING(message):
        print(message)

    def LOG_CURRENT_EXCEPTION():
        import traceback
        traceback.print_exc()


def _import_dual_accuracy_getter():
    try:
        from items.vehicle_mechanics_types import VehicleMechanicKeys
        from vehicles.mechanics.mechanic_helpers import getPlayerVehicleMechanicComponent
        dual_acc_key = VehicleMechanicKeys.DUAL_ACCURACY
        return lambda: getPlayerVehicleMechanicComponent(dual_acc_key)
    except Exception:
        pass
    try:
        from DualAccuracyBase import getPlayerVehicleDualAccuracy
        if callable(getPlayerVehicleDualAccuracy):
            return getPlayerVehicleDualAccuracy
    except Exception:
        pass
    try:
        from DualAccuracy import getPlayerVehicleDualAccuracy
        if callable(getPlayerVehicleDualAccuracy):
            return getPlayerVehicleDualAccuracy
    except Exception:
        pass
    return None


_GET_DUAL_ACCURACY = _import_dual_accuracy_getter()


def _legacy_settings_api():
    try:
        from gui.modsSettingsApi import g_modsSettingsApi, templates
        return g_modsSettingsApi, templates
    except ImportError:
        return None, None


try:
    from gui.aslainMenu import g_modsSettingsApi, templates
    _using_aslain = True
except ImportError:
    g_modsSettingsApi, templates = _legacy_settings_api()
    _using_aslain = False

# WoT's UI APIs use UTF-8 strings on Python 2.7.
_LOCALIZATION = {
    'en': {
        'disable_dragging': 'Disable mouse dragging',
        'show_dispersion': 'Show current accuracy (dispersion line)',
        'show_aim_time': 'Show remaining aim time (seconds line)',
        'debug_aim_logging': 'Debug aim logging ([AIM_DEBUG] in python.log, throttled)',
        'debug_drag_logging': 'Debug drag logging ([DRAG_DEBUG] in python.log, throttled)',
        'font_size': 'Font size (text size)',
        'font_name': 'Font (game font preset)',
        'decimal_dispersion': 'Dispersion decimals (digits after dot)',
        'decimal_aim_time': 'Aim time decimals (digits after dot)',
        'line_spacing': 'Line spacing (gap between the 2 lines)',
        'display_update_interval': 'HUD update interval (seconds; 0 = every frame)',
        'text_color_hex': 'Text color',
        'text_alpha': 'Text alpha',
        'text_shadow': 'Draw text shadow',
        'text_shadow_alpha': 'Text shadow alpha',
        'sec_suffix': 's',
        'mod_desc': 'Shows realtime dispersion and aim time remaining near the crosshair.',
        'text_color_hex_tip': 'RGB color of the HUD text (use Text alpha for opacity).',
        'text_alpha_tip': 'Opacity ranges from 0 (invisible) to 1 (fully opaque).',
        'text_shadow_tip': 'Draw a dark offset copy behind the text (Gambiter HUD only).',
        'text_shadow_alpha_tip': 'Shadow opacity ranges from 0 (invisible) to 1 (strongest).',
    },
    'zh_cn': {
        'disable_dragging': '锁定文字位置',
        'show_dispersion': '显示当前散布',
        'show_aim_time': '显示剩余缩圈时间',
        'debug_aim_logging': '记录瞄准调试日志（python.log 中的 [AIM_DEBUG]）',
        'debug_drag_logging': '记录拖动调试日志（python.log 中的 [DRAG_DEBUG]）',
        'font_size': '字号',
        'font_name': '字体（游戏预设）',
        'decimal_dispersion': '散布保留的小数位数',
        'decimal_aim_time': '缩圈时间保留的小数位数',
        'line_spacing': '行间距',
        'display_update_interval': '刷新间隔（秒，0 表示每帧刷新）',
        'text_color_hex': '文字颜色',
        'text_alpha': '文字不透明度',
        'text_shadow': '显示文字阴影',
        'text_shadow_alpha': '阴影不透明度',
        'sec_suffix': 's',
        'mod_desc': '在准星附近实时显示当前散布和剩余缩圈时间。',
        'text_color_hex_tip': '设置文字的 RGB 颜色。不透明度可单独调整。',
        'text_alpha_tip': '0 表示完全透明，1 表示完全不透明。',
        'text_shadow_tip': '在文字后方绘制深色阴影（仅适用于 Gambiter HUD）。',
        'text_shadow_alpha_tip': '0 表示隐藏阴影，1 表示阴影最深。',
    },
    'zh_tw': {
        'disable_dragging': '鎖定文字位置',
        'show_dispersion': '顯示目前的擴散值',
        'show_aim_time': '顯示剩餘瞄準時間',
        'debug_aim_logging': '記錄瞄準偵錯訊息（python.log 中的 [AIM_DEBUG]）',
        'debug_drag_logging': '記錄拖曳偵錯訊息（python.log 中的 [DRAG_DEBUG]）',
        'font_size': '字型大小',
        'font_name': '字型（遊戲預設）',
        'decimal_dispersion': '擴散值的小數位數',
        'decimal_aim_time': '瞄準時間的小數位數',
        'line_spacing': '行距',
        'display_update_interval': '更新間隔（秒，0 表示每幀更新）',
        'text_color_hex': '文字顏色',
        'text_alpha': '文字不透明度',
        'text_shadow': '顯示文字陰影',
        'text_shadow_alpha': '陰影不透明度',
        'sec_suffix': 's',
        'mod_desc': '在準星附近即時顯示目前的擴散值和剩餘瞄準時間。',
        'text_color_hex_tip': '設定文字的 RGB 顏色。不透明度可單獨調整。',
        'text_alpha_tip': '0 表示完全透明，1 表示完全不透明。',
        'text_shadow_tip': '在文字後方繪製深色陰影（僅適用於 Gambiter HUD）。',
        'text_shadow_alpha_tip': '0 表示隱藏陰影，1 表示陰影最深。',
    },
    'ru': {
        'disable_dragging': 'Отключить перетаскивание мышью',
        'show_dispersion': 'Показывать текущую точность (строка разброса)',
        'show_aim_time': 'Показывать оставшееся время сведения (строка секунд)',
        'debug_aim_logging': 'Логирование сведения ([AIM_DEBUG] в python.log)',
        'debug_drag_logging': 'Логирование перетаскивания ([DRAG_DEBUG] в python.log)',
        'font_size': 'Размер шрифта',
        'font_name': 'Шрифт (пресет игры)',
        'decimal_dispersion': 'Число знаков после запятой для разброса',
        'decimal_aim_time': 'Число знаков после запятой для времени сведения',
        'line_spacing': 'Расстояние между строками',
        'display_update_interval': 'Интервал обновления HUD (0 = каждый кадр)',
        'text_color_hex': 'Цвет текста',
        'text_alpha': 'Непрозрачность текста',
        'text_shadow': 'Отображать тень текста',
        'text_shadow_alpha': 'Непрозрачность тени',
        'sec_suffix': ' сек',
        'mod_desc': 'Показывает разброс в реальном времени и оставшееся время сведения около прицела.',
        'text_color_hex_tip': 'Цвет текста в формате RGB. Непрозрачность настраивается отдельно.',
        'text_alpha_tip': 'От 0 (невидимый текст) до 1 (полностью непрозрачный).',
        'text_shadow_tip': 'Добавляет тёмную тень за текстом (только Gambiter HUD).',
        'text_shadow_alpha_tip': 'От 0 (без тени) до 1 (максимальная непрозрачность).',
    },
    'uk': {
        'disable_dragging': 'Вимкнути перетягування мишею',
        'show_dispersion': 'Показувати поточну точність (рядок розкиду)',
        'show_aim_time': 'Показувати залишок часу зведення (рядок секунд)',
        'debug_aim_logging': 'Логування зведення ([AIM_DEBUG] у python.log)',
        'debug_drag_logging': 'Логування перетягування ([DRAG_DEBUG] у python.log)',
        'font_size': 'Розмір шрифту',
        'font_name': 'Шрифт (пресет гри)',
        'decimal_dispersion': 'Знаків після коми для розкиду',
        'decimal_aim_time': 'Знаків після коми для часу зведення',
        'line_spacing': 'Відстань між рядками',
        'display_update_interval': 'Інтервал оновлення HUD (0 = кожен кадр)',
        'text_color_hex': 'Колір тексту',
        'text_alpha': 'Непрозорість тексту',
        'text_shadow': 'Відображати тінь тексту',
        'text_shadow_alpha': 'Непрозорість тіні',
        'sec_suffix': ' с',
        'mod_desc': 'Показує розкид у реальному часі та залишок часу зведення біля прицілу.',
        'text_color_hex_tip': 'Колір тексту в RGB. Непрозорість налаштовується окремо.',
        'text_alpha_tip': 'Від 0 (невидимий текст) до 1 (повністю непрозорий).',
        'text_shadow_tip': 'Додає темну тінь за текстом (лише Gambiter HUD).',
        'text_shadow_alpha_tip': 'Від 0 (без тіні) до 1 (максимальна непрозорість).',
    },
    'de': {
        'disable_dragging': 'Verschieben mit der Maus deaktivieren',
        'show_dispersion': 'Aktuelle Genauigkeit anzeigen (Streuung)',
        'show_aim_time': 'Restliche Zielzeit anzeigen (Sekunden)',
        'debug_aim_logging': 'Ziel-Fehlerdiagnose ([AIM_DEBUG] in python.log)',
        'debug_drag_logging': 'Zieh-Fehlerdiagnose ([DRAG_DEBUG] in python.log)',
        'font_size': 'Schriftgröße',
        'font_name': 'Schriftart (Spielvoreinstellung)',
        'decimal_dispersion': 'Dezimalstellen für Streuung',
        'decimal_aim_time': 'Dezimalstellen für Zielzeit',
        'line_spacing': 'Zeilenabstand',
        'display_update_interval': 'HUD-Aktualisierungsintervall (0 = jeder Frame)',
        'text_color_hex': 'Textfarbe',
        'text_alpha': 'Textdeckkraft',
        'text_shadow': 'Textschatten anzeigen',
        'text_shadow_alpha': 'Schattendeckkraft',
        'sec_suffix': 's',
        'mod_desc': 'Zeigt die aktuelle Streuung und verbleibende Zielzeit am Fadenkreuz an.',
        'text_color_hex_tip': 'RGB-Textfarbe. Die Deckkraft wird separat eingestellt.',
        'text_alpha_tip': 'Von 0 (unsichtbar) bis 1 (vollständig deckend).',
        'text_shadow_tip': 'Dunklen Schatten hinter dem Text anzeigen (nur Gambiter HUD).',
        'text_shadow_alpha_tip': 'Von 0 (kein Schatten) bis 1 (maximale Deckkraft).',
    },
    'pl': {
        'disable_dragging': 'Wyłącz przeciąganie myszą',
        'show_dispersion': 'Pokaż aktualną celność (linia rozrzutu)',
        'show_aim_time': 'Pokaż pozostały czas celowania (linia sekund)',
        'debug_aim_logging': 'Logowanie celowania ([AIM_DEBUG] w python.log)',
        'debug_drag_logging': 'Logowanie przeciągania ([DRAG_DEBUG] w python.log)',
        'font_size': 'Rozmiar czcionki',
        'font_name': 'Czcionka (ustawienie gry)',
        'decimal_dispersion': 'Miejsca po przecinku dla rozrzutu',
        'decimal_aim_time': 'Miejsca po przecinku dla czasu celowania',
        'line_spacing': 'Odstęp między liniami',
        'display_update_interval': 'Interwał odświeżania HUD (0 = każda klatka)',
        'text_color_hex': 'Kolor tekstu',
        'text_alpha': 'Krycie tekstu',
        'text_shadow': 'Rysuj cień tekstu',
        'text_shadow_alpha': 'Krycie cienia',
        'sec_suffix': 's',
        'mod_desc': 'Pokazuje rozrzut w czasie rzeczywistym i pozostały czas celowania obok celownika.',
        'text_color_hex_tip': 'Kolor tekstu w formacie RGB. Krycie ustawia się osobno.',
        'text_alpha_tip': 'Od 0 (tekst niewidoczny) do 1 (pełne krycie).',
        'text_shadow_tip': 'Dodaje ciemny cień za tekstem (tylko Gambiter HUD).',
        'text_shadow_alpha_tip': 'Od 0 (brak cienia) do 1 (pełne krycie).',
    },
    'fr': {
        'disable_dragging': 'Désactiver le déplacement à la souris',
        'show_dispersion': 'Afficher la précision actuelle (dispersion)',
        'show_aim_time': 'Afficher le temps de visée restant (secondes)',
        'debug_aim_logging': 'Journalisation de visée ([AIM_DEBUG] dans python.log)',
        'debug_drag_logging': 'Journalisation du glissement ([DRAG_DEBUG] dans python.log)',
        'font_size': 'Taille de police',
        'font_name': 'Police (préréglage du jeu)',
        'decimal_dispersion': 'Décimales pour la dispersion',
        'decimal_aim_time': 'Décimales pour le temps de visée',
        'line_spacing': 'Espacement des lignes',
        'display_update_interval': 'Intervalle de mise à jour du HUD (0 = chaque image)',
        'text_color_hex': 'Couleur du texte',
        'text_alpha': 'Opacité du texte',
        'text_shadow': 'Afficher l\'ombre du texte',
        'text_shadow_alpha': 'Opacité de l’ombre',
        'sec_suffix': 's',
        'mod_desc': 'Affiche la dispersion en temps réel et le temps de visée restant près du réticule.',
        'text_color_hex_tip': 'Couleur RVB du texte. L’opacité se règle séparément.',
        'text_alpha_tip': 'De 0 (invisible) à 1 (opaque).',
        'text_shadow_tip': 'Ajoute une ombre sombre derrière le texte (Gambiter HUD uniquement).',
        'text_shadow_alpha_tip': 'De 0 (sans ombre) à 1 (opacité maximale).',
    },
    'cs': {
        'disable_dragging': 'Zakázat tažení myší',
        'show_dispersion': 'Zobrazit aktuální přesnost (rozptyl)',
        'show_aim_time': 'Zobrazit zbývající čas zaměření (sekundy)',
        'debug_aim_logging': 'Logování zaměřování ([AIM_DEBUG] v python.log)',
        'debug_drag_logging': 'Logování tažení ([DRAG_DEBUG] v python.log)',
        'font_size': 'Velikost písma',
        'font_name': 'Písmo (předvolba hry)',
        'decimal_dispersion': 'Desetinná místa pro rozptyl',
        'decimal_aim_time': 'Desetinná místa pro čas zaměření',
        'line_spacing': 'Rozestup řádků',
        'display_update_interval': 'Interval aktualizace HUD (0 = každý snímek)',
        'text_color_hex': 'Barva textu',
        'text_alpha': 'Krytí textu',
        'text_shadow': 'Zobrazit stín textu',
        'text_shadow_alpha': 'Krytí stínu',
        'sec_suffix': 's',
        'mod_desc': 'Zobrazuje rozptyl v reálném čase a zbývající čas zaměření poblíž zaměřovače.',
        'text_color_hex_tip': 'Barva textu v RGB. Krytí se nastavuje samostatně.',
        'text_alpha_tip': 'Od 0 (neviditelný text) do 1 (plné krytí).',
        'text_shadow_tip': 'Přidá tmavý stín za text (pouze Gambiter HUD).',
        'text_shadow_alpha_tip': 'Od 0 (bez stínu) do 1 (plné krytí).',
    },
    'es': {
        'disable_dragging': 'Desactivar arrastre del ratón',
        'show_dispersion': 'Mostrar precisión actual (dispersión)',
        'show_aim_time': 'Mostrar tiempo de apuntado restante (segundos)',
        'debug_aim_logging': 'Depuración de apuntado ([AIM_DEBUG] en python.log)',
        'debug_drag_logging': 'Depuración de arrastre ([DRAG_DEBUG] en python.log)',
        'font_size': 'Tamaño de fuente',
        'font_name': 'Fuente (predeterminada del juego)',
        'decimal_dispersion': 'Decimales para dispersión',
        'decimal_aim_time': 'Decimales para tiempo de apuntado',
        'line_spacing': 'Espaciado de líneas',
        'display_update_interval': 'Intervalo de actualización de HUD (0 = cada cuadro)',
        'text_color_hex': 'Color de texto',
        'text_alpha': 'Opacidad del texto',
        'text_shadow': 'Dibujar sombra de texto',
        'text_shadow_alpha': 'Opacidad de la sombra',
        'sec_suffix': 's',
        'mod_desc': 'Muestra la dispersión en tiempo real y el tiempo de apuntado restante cerca de la retícula.',
        'text_color_hex_tip': 'Color RGB del texto. La opacidad se ajusta por separado.',
        'text_alpha_tip': 'De 0 (invisible) a 1 (opaco).',
        'text_shadow_tip': 'Añade una sombra oscura detrás del texto (solo Gambiter HUD).',
        'text_shadow_alpha_tip': 'De 0 (sin sombra) a 1 (opacidad máxima).',
    },
}


def _client_text():
    try:
        from helpers import getLanguageCode
        language, _, variant = getLanguageCode().lower().replace('-', '_').partition('_')
    except (ImportError, AttributeError, TypeError):
        return _LOCALIZATION['en']
    if language == 'zh':
        # An explicit script takes precedence over the region, as in zh-Hans-HK.
        traditional = variant.partition('_')[0] in ('hant', 'tw', 'hk', 'mo')
        language = 'zh_tw' if traditional else 'zh_cn'
    elif language == 'ua':
        language = 'uk'
    return _LOCALIZATION.get(language, _LOCALIZATION['en'])


_TEXT = _client_text()


def _caphhh_to_positive_float(value):
    if value is None:
        return None
    try:
        fv = float(value)
        if fv > 0.0:
            return fv
    except Exception:
        pass
    return None


def _caphhh_get_dispersion_info(avatar):
    """Read _PlayerAvatar__dispersionInfo (list of >= 1 element)."""
    if avatar is None:
        return None
    try:
        di = getattr(avatar, '_PlayerAvatar__dispersionInfo', None)
        if di is not None and hasattr(di, '__len__') and len(di) >= 1:
            return di
    except Exception:
        pass
    return None


def _caphhh_get_vehicle_descriptor(avatar):
    """
    Read the active vehicle descriptor matching Avatar.py's
    __getDetailedVehicleDescriptor() so siege-mode state changes are reflected.
    """
    if avatar is None:
        return None
    for method_name in ('_PlayerAvatar__getDetailedVehicleDescriptor', 'getVehicleDescriptor'):
        getter = getattr(avatar, method_name, None)
        if callable(getter):
            try:
                descr = getter()
                if descr is not None:
                    return descr
            except Exception:
                pass
    try:
        return getattr(avatar, 'vehicleTypeDescriptor', None)
    except Exception:
        return None


def _caphhh_get_dual_accuracy_factor():
    getter = _GET_DUAL_ACCURACY
    if not callable(getter):
        return 1.0
    try:
        dual_accuracy = getter()
        if dual_accuracy is None:
            return 1.0
        factor_getter = getattr(dual_accuracy, 'getCurrentDualAccuracyFactor', None)
        if callable(factor_getter):
            factor = _caphhh_to_positive_float(factor_getter())
            if factor is not None:
                return factor
    except Exception:
        pass
    return 1.0


def _caphhh_detect_aiming_time_index(di, aiming_time):
    """
    Detect whether __dispersionInfo stores aimingTime at index [5] (WG 2.4.x)
    or index [4] (Lesta / older clients) when unambiguous.
    """
    if di is None or aiming_time is None:
        return None
    matches = []
    for idx in (5, 4):
        if len(di) > idx:
            val = _caphhh_to_positive_float(di[idx])
            if val is not None and abs(val - aiming_time) <= 1e-6:
                matches.append(idx)
    if len(matches) == 1:
        return matches[0]
    return None


def _caphhh_resolve_aiming_time_seconds(avatar):
    """
    Fallback aimingTime lookup from __dispersionInfo or gun descriptor.
    WG 2.4.x packs aimingTime at index [5] (afterShot at [4]);
    Lesta / older clients pack aimingTime at index [4] (afterShot at [5]).
    """
    di = _caphhh_get_dispersion_info(avatar)
    if di is not None:
        detected_idx = AIMING_RUNTIME.get('aiming_time_index')
        indices = (detected_idx,) if detected_idx in (4, 5) else (5, 4)
        for idx in indices:
            if len(di) > idx:
                v = _caphhh_to_positive_float(di[idx])
                if v is not None:
                    return v

    descr = _caphhh_get_vehicle_descriptor(avatar)
    if descr is not None:
        try:
            gun = getattr(descr, 'gun', None)
            if gun is not None:
                for key in ('aimingTime', 'aimTime'):
                    v = _caphhh_get_value(gun, key)
                    fv = _caphhh_to_positive_float(v)
                    if fv is not None:
                        return fv
        except Exception:
            pass
    return 0.0


def _caphhh_ideal_dispersion(avatar):
    """
    Stationary ideal dispersion angle matching Avatar.py:
      detailedDescriptor.gun.shotDispersionAngle * dispersionInfo[0] * currentDualAccuracyFactor
    """
    if avatar is None:
        return None
    try:
        descr = _caphhh_get_vehicle_descriptor(avatar)
        if descr is None:
            return None
        gun = getattr(descr, 'gun', None)
        if gun is None:
            return None
        base = _caphhh_to_positive_float(_caphhh_get_value(gun, 'shotDispersionAngle'))
        if base is None:
            return None
    except Exception:
        return None

    mult = None
    di = _caphhh_get_dispersion_info(avatar)
    if di is not None and len(di) > 0:
        mult = _caphhh_to_positive_float(di[0])
    if mult is None:
        vehicle_id = getattr(avatar, 'playerVehicleID', None)
        if AIMING_RUNTIME.get('vehicle_id') == vehicle_id:
            mult = _caphhh_to_positive_float(AIMING_RUNTIME.get('mult_factor'))
    if mult is None:
        mult = 1.0

    return base * mult * _caphhh_get_dual_accuracy_factor()


def _caphhh_get_value(obj, key):
    try:
        if obj is None:
            return None
        if hasattr(obj, 'get'):
            return obj.get(key)
        if isinstance(obj, dict):
            return obj.get(key)
        return getattr(obj, key, None)
    except Exception:
        return None


def _caphhh_compute_aim_time(aiming_time, current_angle, ideal_angle):
    """Exact inverse of Avatar.py exponential decay: aimingTime * ln(current / ideal)."""
    if aiming_time <= 0.0 or ideal_angle is None or ideal_angle <= 1e-12:
        return 0.0
    try:
        cur = float(current_angle)
    except Exception:
        return 0.0
    if cur <= ideal_angle * 1.000000001:
        return 0.0
    return max(aiming_time * math.log(cur / ideal_angle), 0.0)


def reset_floor_tracker():
    pass


AIMING_RUNTIME = {
    'vehicle_id': None,
    'ideal_dispersion': None,
    'mult_factor': None,
    'aiming_time': 0.0,
    'aiming_time_index': None,
}
_AIMING_DEBUG_LAST_TIME = -9999.0
_DRAG_DEBUG_LAST_TIME = -9999.0

# Minimum spacing between HUD refreshes; actual value is SETTINGS['display_update_interval'].
_last_display_update_time = None

# Last values shown on HUD (for repositioning during Ctrl+drag without a fresh dispersion sample).
_last_hud_dispersion = 0.0
_last_hud_aim_time = 0.0


def _now_display_clock():
    if BigWorld is not None:
        try:
            return BigWorld.time()
        except Exception:
            pass
    import time
    return time.time()


def _reset_aiming_runtime():
    global _last_display_update_time
    AIMING_RUNTIME['vehicle_id'] = None
    AIMING_RUNTIME['ideal_dispersion'] = None
    AIMING_RUNTIME['mult_factor'] = None
    AIMING_RUNTIME['aiming_time'] = 0.0
    AIMING_RUNTIME['aiming_time_index'] = None
    _last_display_update_time = None


def _aiming_debug_log(message):
    if not SETTINGS.get('debug_aim_logging', False):
        return
    global _AIMING_DEBUG_LAST_TIME
    try:
        now = BigWorld.time() if BigWorld is not None else 0.0
    except Exception:
        now = 0.0
    if now - _AIMING_DEBUG_LAST_TIME < 1.0:
        return
    _AIMING_DEBUG_LAST_TIME = now
    log('[AIM_DEBUG] %s' % message)


def _drag_debug_log(message, force=False):
    if not SETTINGS.get('debug_drag_logging', False):
        return
    global _DRAG_DEBUG_LAST_TIME
    try:
        now = BigWorld.time() if BigWorld is not None else 0.0
    except Exception:
        now = 0.0
    if not force and now - _DRAG_DEBUG_LAST_TIME < 0.25:
        return
    _DRAG_DEBUG_LAST_TIME = now
    log('[DRAG_DEBUG] %s' % message)


MOD_ID = 'caphhh.realtimeDispersionAimTimeRemaining'
MOD_NAME = 'Realtime Dispersion & Aim Time Remaining'
MOD_VERSION = '1.3.0'
CONFIG_FOLDER_NAME = 'RealtimeDispersion&AimTimeRemaining'
CONFIG_RELATIVE_PATH = os.path.join('mods', 'configs', CONFIG_FOLDER_NAME, 'config.json')
LEGACY_CONFIG_RELATIVE_PATHS = (
    os.path.join('mods', 'configs', 'currentAccAndAimTime', 'config.json'),
    os.path.join('mods', 'configs', 'caphhh.current_acc_and_aim_time', 'config.json'),
)
DEFAULT_FONT_CHOICES = (
    'default_small.font',
    'default_medium.font',
    'default_large.font',
)

# Seconds between HUD text updates; 0 = no throttle (every getOwnVehicleShotDispersionAngle call).
DEFAULT_DISPLAY_UPDATE_INTERVAL = 0.033

DEFAULT_SETTINGS = {
    'enabled': True,
    'disable_dragging': False,
    'show_dispersion': True,
    'show_aim_time': True,
    'debug_aim_logging': False,
    'debug_drag_logging': False,
    'font_size': 24.0,
    'font_name': DEFAULT_FONT_CHOICES[1],
    'decimal_dispersion': 3,
    'decimal_aim_time': 2,
    'offset_x': 0.0,
    'offset_y': 0.0,
    'offset_x_arcade': 0.0,
    'offset_y_arcade': 0.0,
    'offset_x_sniper': 0.0,
    'offset_y_sniper': 0.0,
    'line_spacing': 0.02,
    'display_update_interval': DEFAULT_DISPLAY_UPDATE_INTERVAL,
    'color': [235, 248, 255, 255],
    # Mirrors DistanceMarker-style ModsSettingsAPI: ColorChoice + alpha slider + shadow checkbox.
    'text_color_hex': 'EBF8FF',
    'text_alpha': 1.0,
    'text_shadow': False,
    'text_shadow_alpha': 0.45,
}
POSITION_SETTING_KEYS = (
    'offset_x',
    'offset_y',
    'offset_x_arcade',
    'offset_y_arcade',
    'offset_x_sniper',
    'offset_y_sniper',
)


def _build_float_range(start, stop, step):
    values = []
    current = int(round(start / step))
    finish = int(round(stop / step))
    while current <= finish:
        values.append(round(current * step, 3))
        current += 1
    return values


SETTING_OPTIONS = {
    'font_size': [float(value) for value in range(8, 49)],
    'font_name': list(DEFAULT_FONT_CHOICES),
    'decimal_dispersion': [value for value in range(0, 7)],
    'decimal_aim_time': [value for value in range(0, 5)],
    'offset_x': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y': _build_float_range(-0.30, 0.30, 0.01),
    'offset_x_arcade': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y_arcade': _build_float_range(-0.30, 0.30, 0.01),
    'offset_x_sniper': _build_float_range(-0.30, 0.30, 0.01),
    'offset_y_sniper': _build_float_range(-0.30, 0.30, 0.01),
    'line_spacing': _build_float_range(0.00, 0.10, 0.005),
    'display_update_interval': (
        0.0,
        1.0 / 120.0,
        1.0 / 60.0,
        1.0 / 30.0,
        DEFAULT_DISPLAY_UPDATE_INTERVAL,
        0.25,
        0.5,
        1.0,
        2.0,
    ),
}

try:
    STRING_TYPES = (basestring,)
except NameError:
    STRING_TYPES = (str,)

try:
    INTEGER_TYPES = (int, long)
except NameError:
    INTEGER_TYPES = (int,)


SETTINGS = copy.deepcopy(DEFAULT_SETTINGS)
SETTINGS_TEMPLATE = None
HOOKS_INSTALLED = False
MOD_INITIALIZED = False


def log(message):
    LOG_WARNING('[%s] %s' % (MOD_NAME, message))


def _clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def _to_bool(value, default):
    if isinstance(value, bool):
        return value
    if value in (0, 1):
        return bool(value)
    return default


def _to_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _to_int(value, default):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _normalize_color(value):
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        return list(DEFAULT_SETTINGS['color'])
    result = []
    for channel in value:
        result.append(int(_clamp(_to_int(channel, 255), 0, 255)))
    return result


def _rgb_tuple_to_hex_upper(rgb):
    try:
        return '%02X%02X%02X' % (
            int(_clamp(_to_int(rgb[0], 255), 0, 255)),
            int(_clamp(_to_int(rgb[1], 255), 0, 255)),
            int(_clamp(_to_int(rgb[2], 255), 0, 255)),
        )
    except Exception:
        return DEFAULT_SETTINGS['text_color_hex']


def _hex_string_to_rgb_three(value):
    if value is None:
        return None
    if isinstance(value, STRING_TYPES):
        s = value.strip().lstrip('#').upper()
        if len(s) >= 6:
            s = s[:6]
            try:
                return (
                    int(s[0:2], 16),
                    int(s[2:4], 16),
                    int(s[4:6], 16),
                )
            except Exception:
                return None
    return None


def sanitize_settings(raw_settings):
    data = copy.deepcopy(DEFAULT_SETTINGS)
    raw_keys = set(raw_settings.keys()) if isinstance(raw_settings, dict) else set()
    if isinstance(raw_settings, dict):
        data.update(raw_settings)

    data['enabled'] = _to_bool(data.get('enabled'), DEFAULT_SETTINGS['enabled'])
    data['disable_dragging'] = _to_bool(data.get('disable_dragging'), DEFAULT_SETTINGS['disable_dragging'])
    data['show_dispersion'] = _to_bool(data.get('show_dispersion'), DEFAULT_SETTINGS['show_dispersion'])
    data['show_aim_time'] = _to_bool(data.get('show_aim_time'), DEFAULT_SETTINGS['show_aim_time'])
    data['debug_aim_logging'] = _to_bool(data.get('debug_aim_logging'), DEFAULT_SETTINGS['debug_aim_logging'])
    data['debug_drag_logging'] = _to_bool(data.get('debug_drag_logging'), DEFAULT_SETTINGS['debug_drag_logging'])
    data['font_size'] = _clamp(_to_float(data.get('font_size'), DEFAULT_SETTINGS['font_size']), 8.0, 48.0)
    data['font_name'] = data.get('font_name')
    if data['font_name'] not in DEFAULT_FONT_CHOICES:
        data['font_name'] = DEFAULT_SETTINGS['font_name']
    data['decimal_dispersion'] = _clamp(_to_int(data.get('decimal_dispersion'), DEFAULT_SETTINGS['decimal_dispersion']), 0, 6)
    data['decimal_aim_time'] = _clamp(_to_int(data.get('decimal_aim_time'), DEFAULT_SETTINGS['decimal_aim_time']), 0, 4)
    data['offset_x'] = _clamp(_to_float(data.get('offset_x'), DEFAULT_SETTINGS['offset_x']), -0.5, 0.5)
    data['offset_y'] = _clamp(_to_float(data.get('offset_y'), DEFAULT_SETTINGS['offset_y']), -0.5, 0.5)
    data['offset_x_arcade'] = _clamp(_to_float(data.get('offset_x_arcade'), data['offset_x']), -0.5, 0.5)
    data['offset_y_arcade'] = _clamp(_to_float(data.get('offset_y_arcade'), data['offset_y']), -0.5, 0.5)
    data['offset_x_sniper'] = _clamp(_to_float(data.get('offset_x_sniper'), data['offset_x']), -0.5, 0.5)
    data['offset_y_sniper'] = _clamp(_to_float(data.get('offset_y_sniper'), data['offset_y']), -0.5, 0.5)
    data['line_spacing'] = _clamp(_to_float(data.get('line_spacing'), DEFAULT_SETTINGS['line_spacing']), 0.0, 0.2)
    interval = _to_float(data.get('display_update_interval'), DEFAULT_SETTINGS['display_update_interval'])
    if interval <= 0.0:
        data['display_update_interval'] = 0.0
    else:
        data['display_update_interval'] = _clamp(interval, 1.0 / 360.0, 10.0)
    data['color'] = _normalize_color(data.get('color'))

    if 'text_alpha' not in raw_keys:
        data['text_alpha'] = _clamp(float(data['color'][3]) / 255.0, 0.0, 1.0)
    else:
        data['text_alpha'] = _clamp(_to_float(data.get('text_alpha'), DEFAULT_SETTINGS['text_alpha']), 0.0, 1.0)
    data['text_shadow'] = _to_bool(data.get('text_shadow'), DEFAULT_SETTINGS['text_shadow'])
    data['text_shadow_alpha'] = _clamp(_to_float(data.get('text_shadow_alpha'), DEFAULT_SETTINGS['text_shadow_alpha']), 0.0, 1.0)
    try:
        data['color'][3] = int(round(data['text_alpha'] * 255.0))
    except Exception:
        data['color'][3] = int(round(DEFAULT_SETTINGS['text_alpha'] * 255.0))

    if 'text_color_hex' in raw_keys:
        hex_in = data.get('text_color_hex', '')
        if isinstance(hex_in, STRING_TYPES):
            rgb = _hex_string_to_rgb_three(hex_in)
            if rgb is not None:
                data['color'][0], data['color'][1], data['color'][2] = rgb
    data['text_color_hex'] = _rgb_tuple_to_hex_upper(data['color'])

    # Keep legacy keys in sync with current mode defaults for backward compatibility.
    data['offset_x'] = data['offset_x_arcade']
    data['offset_y'] = data['offset_y_arcade']

    return data


def _without_position_settings(raw_settings):
    if not isinstance(raw_settings, dict):
        return {}
    filtered = copy.deepcopy(raw_settings)
    for key in POSITION_SETTING_KEYS:
        filtered.pop(key, None)
    return filtered


def _get_ctrl_mode_name():
    if BigWorld is None:
        return ''
    try:
        avatar = BigWorld.player()
    except Exception:
        return ''
    if avatar is None:
        return ''
    try:
        handler = getattr(avatar, 'inputHandler', None)
        mode_name = getattr(handler, 'ctrlModeName', '') if handler is not None else ''
        return str(mode_name or '').lower()
    except Exception:
        return ''


def _is_sniper_mode():
    mode_name = _get_ctrl_mode_name()
    return 'sniper' in mode_name


def _get_active_offset_keys():
    if _is_sniper_mode():
        return 'offset_x_sniper', 'offset_y_sniper'
    return 'offset_x_arcade', 'offset_y_arcade'


def _get_active_offsets():
    x_key, y_key = _get_active_offset_keys()
    return (
        _clamp(_to_float(SETTINGS.get(x_key, SETTINGS.get('offset_x', DEFAULT_SETTINGS['offset_x'])), DEFAULT_SETTINGS['offset_x']), -0.5, 0.5),
        _clamp(_to_float(SETTINGS.get(y_key, SETTINGS.get('offset_y', DEFAULT_SETTINGS['offset_y'])), DEFAULT_SETTINGS['offset_y']), -0.5, 0.5),
    )


def _set_offsets_for_keys(x_key, y_key, offset_x, offset_y):
    SETTINGS[x_key] = _clamp(_to_float(offset_x, SETTINGS.get(x_key, 0.0)), -0.5, 0.5)
    SETTINGS[y_key] = _clamp(_to_float(offset_y, SETTINGS.get(y_key, 0.0)), -0.5, 0.5)
    # legacy mirror
    SETTINGS['offset_x'] = SETTINGS[x_key]
    SETTINGS['offset_y'] = SETTINGS[y_key]


def _set_active_offsets(offset_x, offset_y):
    x_key, y_key = _get_active_offset_keys()
    _set_offsets_for_keys(x_key, y_key, offset_x, offset_y)


def get_config_path():
    return CONFIG_RELATIVE_PATH


def ensure_config_directory():
    config_path = get_config_path()
    config_dir = os.path.dirname(config_path)
    if config_dir and not os.path.isdir(config_dir):
        os.makedirs(config_dir)


def load_config():
    global SETTINGS
    config_path = get_config_path()
    source_path = config_path
    if not os.path.isfile(config_path):
        source_path = None
        for legacy_path in LEGACY_CONFIG_RELATIVE_PATHS:
            if os.path.isfile(legacy_path):
                source_path = legacy_path
                break
        if source_path is None:
            SETTINGS = sanitize_settings(DEFAULT_SETTINGS)
            save_config()
            return

    try:
        config_file = open(source_path, 'r')
        try:
            SETTINGS = sanitize_settings(json.load(config_file))
        finally:
            config_file.close()
        if source_path != config_path:
            save_config()
    except Exception:
        LOG_CURRENT_EXCEPTION()
        SETTINGS = sanitize_settings(DEFAULT_SETTINGS)


def save_config():
    config_path = get_config_path()
    try:
        ensure_config_directory()
        config_file = open(config_path, 'w')
        try:
            json.dump(SETTINGS, config_file, indent=4, sort_keys=True)
        finally:
            config_file.close()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def detour(original, hook):
    def wrapper(*args, **kwargs):
        return hook(original, *args, **kwargs)

    wrapper._caphhh_wrapped = True
    wrapper._caphhh_original = original
    return wrapper


def install_hook(target, attribute_name, hook):
    original = getattr(target, attribute_name, None)
    if not callable(original):
        log('Skipped missing hook target %s.%s' % (target.__name__, attribute_name))
        return False
    if getattr(original, '_caphhh_wrapped', False):
        return True
    setattr(target, attribute_name, detour(original, hook))
    return True


class CrosshairTextRenderer(object):
    def __init__(self):
        self._dispersion_label = None
        self._aim_time_label = None
        self._guiflash_created = set()
        self._backend_logged = False
        self._first_update_logged = False
        self._guiflash_failure_logged = False
        self._label_aliases = {
            'dispersion': 'caphhhCurrentDispersionLabel',
            'aim_time': 'caphhhAimTimeLabel',
        }

    def _is_guiflash_ready(self):
        return g_guiFlash is not None and COMPONENT_TYPE is not None

    def _log_backend_once(self):
        if self._backend_logged:
            return
        self._backend_logged = True
        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        offset_x, offset_y = _get_active_offsets()
        backend = 'gambiter.guiflash' if self._is_guiflash_ready() else 'GUI.Text'
        guiflash_ui = None
        guiflash_cache_size = None
        if gambiter_flash_module is not None:
            try:
                guiflash_ui = getattr(getattr(gambiter_flash_module, 'g_guiViews', None), 'ui', None) is not None
            except Exception:
                guiflash_ui = None
            try:
                cache = getattr(gambiter_flash_module, 'g_guiCache', None)
                if cache is not None and hasattr(cache, 'getKeys'):
                    guiflash_cache_size = len(cache.getKeys())
            except Exception:
                guiflash_cache_size = None
        log('Renderer backend=%s gui=%r guiflash=%r component_type=%r import_error=%r screen=%dx%d offsets=(%.4f, %.4f) line_spacing=%.4f' % (
            backend,
            GUI is not None,
            g_guiFlash is not None,
            COMPONENT_TYPE is not None,
            _GUIFLASH_IMPORT_ERROR,
            screen_width,
            screen_height,
            offset_x,
            offset_y,
            float(SETTINGS.get('line_spacing', 0.0)),
        ))
        log('Renderer backend state guiflash_ui=%r guiflash_cache_size=%r' % (
            guiflash_ui,
            guiflash_cache_size,
        ))

    def _log_first_update_once(self, visible_texts):
        if self._first_update_logged:
            return
        self._first_update_logged = True
        positions = []
        line_index = 0
        for kind, _text in visible_texts:
            if self._is_guiflash_ready():
                positions.append((kind, self._pixel_position_for_line(line_index)))
            else:
                screen_width = 1920
                screen_height = 1080
                if BigWorld is not None:
                    try:
                        screen_width = max(1, int(BigWorld.screenWidth()))
                        screen_height = max(1, int(BigWorld.screenHeight()))
                    except Exception:
                        pass
                offset_x, offset_y = _get_active_offsets()
                positions.append((kind, (
                    int((screen_width * 0.5) + (offset_x * screen_width)),
                    int((screen_height * 0.5) + (offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index)),
                )))
            line_index += 1
        log('Renderer first update backend=%s texts=%r positions=%r' % (
            'gambiter.guiflash' if self._is_guiflash_ready() else 'GUI.Text',
            [kind for kind, _text in visible_texts],
            positions,
        ))

    def _color_to_html(self):
        color = SETTINGS['color']
        return '#%02X%02X%02X' % (color[0], color[1], color[2])

    def _make_html_text(self, text):
        return "<font size='%d' color='%s'>%s</font>" % (
            int(round(SETTINGS['font_size'])),
            self._color_to_html(),
            text,
        )

    def _make_html_shadow_layer(self, text):
        return "<font size='%d' color='#000000'>%s</font>" % (
            int(round(SETTINGS['font_size'])),
            text,
        )

    def _guiflash_base_props(self, html, x_position, y_position, alpha_override=None, z_index=None):
        # Gambiter LabelEx applies a default DropShadowFilter on the TextField (gray, blurred),
        # which reads as a colored halo around white text. Passing shadow=None clears filters.
        props = {
            'text': html,
            'x': x_position,
            'y': y_position,
            'alignX': 'center',
            'alignY': 'center',
            'visible': True,
            'shadow': None,
        }
        if z_index is not None:
            props['index'] = int(z_index)
        try:
            if alpha_override is None:
                alpha = _clamp(_to_float(SETTINGS.get('text_alpha', 1.0), 1.0), 0.0, 1.0)
            else:
                alpha = _clamp(_to_float(alpha_override, 1.0), 0.0, 1.0)
            props['alpha'] = alpha
        except Exception:
            pass
        return props

    def _pixel_position_for_line(self, line_index):
        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        offset_x, offset_y = _get_active_offsets()
        x_position = int(offset_x * screen_width)
        y_position = int((offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index))
        return x_position, y_position

    def _put_guiflash_component(self, alias, props):
        if not self._is_guiflash_ready():
            return
        if alias in self._guiflash_created:
            try:
                g_guiFlash.updateComponent(alias, props, None)
                return
            except Exception:
                if not self._guiflash_failure_logged:
                    self._guiflash_failure_logged = True
                    log('GUIFlash updateComponent failed alias=%s props=%r' % (alias, props))
                    LOG_CURRENT_EXCEPTION()
                try:
                    g_guiFlash.deleteComponent(alias)
                except Exception:
                    pass
                self._guiflash_created.discard(alias)
        try:
            g_guiFlash.createComponent(alias, COMPONENT_TYPE.LABEL, props)
            self._guiflash_created.add(alias)
        except Exception:
            if not self._guiflash_failure_logged:
                self._guiflash_failure_logged = True
                log('GUIFlash createComponent failed alias=%s props=%r' % (alias, props))
                LOG_CURRENT_EXCEPTION()

    def _delete_guiflash_one(self, alias):
        if not self._is_guiflash_ready():
            return
        if alias not in self._guiflash_created:
            return
        try:
            g_guiFlash.deleteComponent(alias)
        except Exception:
            pass
        self._guiflash_created.discard(alias)

    def _create_or_update_guiflash_label(self, alias, text, line_index):
        if not self._is_guiflash_ready():
            return

        x_position, y_position = self._pixel_position_for_line(line_index)
        shadow_dx = 2
        shadow_dy = 2
        base_index = 300 + (line_index * 10)

        if SETTINGS.get('text_shadow', True):
            shadow_alias = alias + '_shadow'
            shadow_alpha = _clamp(
                _to_float(SETTINGS.get('text_alpha', 1.0), 1.0) * _to_float(SETTINGS.get('text_shadow_alpha', 0.45), 0.45),
                0.0, 1.0
            )
            shadow_props = self._guiflash_base_props(
                self._make_html_shadow_layer(text),
                x_position + shadow_dx,
                y_position + shadow_dy,
                alpha_override=shadow_alpha,
                z_index=base_index,
            )
            self._put_guiflash_component(shadow_alias, shadow_props)
        else:
            self._delete_guiflash_one(alias + '_shadow')

        main_props = self._guiflash_base_props(
            self._make_html_text(text),
            x_position,
            y_position,
            z_index=base_index + 1,
        )
        self._put_guiflash_component(alias, main_props)

    def _delete_guiflash_label(self, alias):
        self._delete_guiflash_one(alias)
        self._delete_guiflash_one(alias + '_shadow')

    def _create_label(self):
        if self._is_guiflash_ready():
            return True
        if GUI is None:
            return None
        try:
            label = GUI.Text('')
        except Exception:
            LOG_CURRENT_EXCEPTION()
            return None

        self._safe_set(label, 'visible', False)
        self._safe_set(label, 'horizontalAnchor', 'CENTER')
        self._safe_set(label, 'verticalAnchor', 'CENTER')
        self._safe_set(label, 'horizontalPositionMode', 'PIXEL')
        self._safe_set(label, 'verticalPositionMode', 'PIXEL')
        self._safe_set(label, 'colourFormatting', True)
        self._safe_set(label, 'explicitSize', (400, 40))
        self._safe_set(label, 'text', '')
        self._safe_set(label, 'font', SETTINGS['font_name'])
        self._safe_set(label, 'scale', SETTINGS['font_size'] / 16.0)
        self._safe_set(label, 'position', (0, 0, 0.75))
        self._safe_set(label, 'colour', tuple(SETTINGS['color']))
        self._safe_set(label, 'shadow', SETTINGS.get('text_shadow', True))

        try:
            GUI.addRoot(label)
        except Exception:
            LOG_CURRENT_EXCEPTION()
            return None
        return label

    def _safe_set(self, target, attribute_name, value):
        try:
            setattr(target, attribute_name, value)
        except Exception:
            pass

    def _remove_label(self, label):
        if self._is_guiflash_ready():
            return
        if label is None or GUI is None:
            return
        try:
            GUI.delRoot(label)
        except Exception:
            pass

    def ensure(self):
        self._log_backend_once()
        if self._is_guiflash_ready():
            return
        if self._dispersion_label is None:
            self._dispersion_label = self._create_label()
        if self._aim_time_label is None:
            self._aim_time_label = self._create_label()

    def destroy(self):
        for alias in self._label_aliases.values():
            self._delete_guiflash_label(alias)
        self._remove_label(self._dispersion_label)
        self._remove_label(self._aim_time_label)
        self._dispersion_label = None
        self._aim_time_label = None

    def apply_settings(self):
        if self._is_guiflash_ready():
            return
        for label in (self._dispersion_label, self._aim_time_label):
            if label is None:
                continue
            self._safe_set(label, 'font', SETTINGS['font_name'])
            self._safe_set(label, 'scale', SETTINGS['font_size'] / 16.0)
            self._safe_set(label, 'colour', tuple(SETTINGS['color']))
            self._safe_set(label, 'shadow', SETTINGS.get('text_shadow', True))

    def _hud_label_centers_pixels(self):
        """Screen pixel centers for each visible line (matches update() layout)."""
        sw = 1920
        sh = 1080
        if BigWorld is not None:
            try:
                sw = max(1, int(BigWorld.screenWidth()))
                sh = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass
        centers = []
        line_index = 0
        offset_x, offset_y = _get_active_offsets()
        if SETTINGS.get('show_dispersion', True):
            # Mouse position from GUI.mcursor() is in absolute screen pixels.
            # Guiflash LabelEx with alignX/alignY='center' also ends up centered on screen with
            # x/y used as offsets, so hit-test centers must be absolute (center + offset).
            cx = int((sw * 0.5) + (offset_x * sw))
            cy = int((sh * 0.5) + (offset_y * sh) + (SETTINGS['line_spacing'] * sh * line_index))
            centers.append((cx, cy))
            line_index += 1
        if SETTINGS.get('show_aim_time', True):
            cx = int((sw * 0.5) + (offset_x * sw))
            cy = int((sh * 0.5) + (offset_y * sh) + (SETTINGS['line_spacing'] * sh * line_index))
            centers.append((cx, cy))
        return centers

    def is_point_over_hud(self, mx, my):
        if not SETTINGS.get('enabled', True):
            return False
        centers = self._hud_label_centers_pixels()
        if not centers:
            return False
        fs = float(SETTINGS.get('font_size', 28))
        # Generous box: HTML label width varies; guiflash shadow layer extends past main text.
        half_w = max(120.0, fs * 6.5)
        half_h = max(18.0, fs * 0.9)
        if self._is_guiflash_ready():
            half_w *= 1.4
            half_h *= 1.4
        ys = [c[1] for c in centers]
        cx = centers[0][0]
        top = min(ys) - half_h
        bottom = max(ys) + half_h
        left = cx - half_w
        right = cx + half_w
        return left <= mx <= right and top <= my <= bottom

    def _set_label_state(self, label, text, line_index):
        if label is None:
            return

        screen_width = 1920
        screen_height = 1080
        if BigWorld is not None:
            try:
                screen_width = max(1, int(BigWorld.screenWidth()))
                screen_height = max(1, int(BigWorld.screenHeight()))
            except Exception:
                pass

        offset_x, offset_y = _get_active_offsets()
        x_position = int((screen_width * 0.5) + (offset_x * screen_width))
        y_position = int((screen_height * 0.5) + (offset_y * screen_height) + (SETTINGS['line_spacing'] * screen_height * line_index))

        self._safe_set(label, 'text', text)
        self._safe_set(label, 'position', (x_position, y_position, 0.75))
        self._safe_set(label, 'visible', True)

    def hide(self):
        if self._is_guiflash_ready():
            for alias in self._label_aliases.values():
                self._delete_guiflash_label(alias)
            return
        for label in (self._dispersion_label, self._aim_time_label):
            if label is not None:
                self._safe_set(label, 'visible', False)

    def update(self, dispersion, aim_time_remaining):
        if GUI is None and not self._is_guiflash_ready():
            return

        self.ensure()
        self.apply_settings()

        if not SETTINGS['enabled']:
            self.hide()
            return

        visible_texts = []
        if SETTINGS['show_dispersion']:
            visible_texts.append(('dispersion', ('%%.%df' % SETTINGS['decimal_dispersion']) % dispersion))
        if SETTINGS['show_aim_time']:
            visible_texts.append(('aim_time', ('%%.%df' % SETTINGS['decimal_aim_time']) % aim_time_remaining + _TEXT['sec_suffix']))

        if not visible_texts:
            self.hide()
            return

        self._log_first_update_once(visible_texts)

        shown_kinds = set()
        line_index = 0
        for kind, text in visible_texts:
            shown_kinds.add(kind)
            if self._is_guiflash_ready():
                self._create_or_update_guiflash_label(self._label_aliases[kind], text, line_index)
            elif kind == 'dispersion':
                self._set_label_state(self._dispersion_label, text, line_index)
            elif kind == 'aim_time':
                self._set_label_state(self._aim_time_label, text, line_index)
            line_index += 1

        for kind in ('dispersion', 'aim_time'):
            if kind in shown_kinds:
                continue
            if self._is_guiflash_ready():
                self._delete_guiflash_label(self._label_aliases[kind])
            elif kind == 'dispersion' and self._dispersion_label is not None:
                self._safe_set(self._dispersion_label, 'visible', False)
            elif kind == 'aim_time' and self._aim_time_label is not None:
                self._safe_set(self._aim_time_label, 'visible', False)


RENDERER = CrosshairTextRenderer()


class _HudDragController(object):
    """Battle-only HUD drag: Ctrl + left mouse on text, same idea as DistanceMarker."""

    def __init__(self):
        self._dragging = False
        self._left_down = False
        self._keys_registered = False
        self._drag_start_px = None
        self._drag_start_py = None
        self._drag_start_offset_x = 0.0
        self._drag_start_offset_y = 0.0
        self._drag_offset_x_key = 'offset_x_arcade'
        self._drag_offset_y_key = 'offset_y_arcade'

    def install(self):
        if InputHandler is None or Keys is None or GUI is None:
            return
        if self._keys_registered:
            return
        try:
            InputHandler.g_instance.onKeyDown += self._on_key_down
            InputHandler.g_instance.onKeyUp += self._on_key_up
            self._keys_registered = True
        except Exception:
            pass

    def uninstall(self):
        self._left_down = False
        self.end_drag(save=True)
        if not self._keys_registered:
            return
        try:
            InputHandler.g_instance.onKeyDown -= self._on_key_down
            InputHandler.g_instance.onKeyUp -= self._on_key_up
        except Exception:
            pass
        self._keys_registered = False

    @staticmethod
    def _is_left_mouse(event):
        try:
            return event.isMouseButton() and event.key == Keys.KEY_LEFTMOUSE
        except Exception:
            return False

    @staticmethod
    def _is_key_down(key_code):
        if BigWorld is None or key_code is None:
            return False
        try:
            return bool(BigWorld.isKeyDown(key_code))
        except Exception:
            return False

    def _is_ctrl_pressed(self):
        left = getattr(Keys, 'KEY_LCONTROL', None)
        right = getattr(Keys, 'KEY_RCONTROL', None)
        generic = getattr(Keys, 'KEY_CONTROL', None)
        return self._is_key_down(left) or self._is_key_down(right) or self._is_key_down(generic)

    def _is_left_pressed(self):
        return self._is_key_down(getattr(Keys, 'KEY_LEFTMOUSE', None))

    def _try_begin_drag(self, reason):
        if SETTINGS['disable_dragging']:
            return
        # Scaleform may own focus even when the cursor is inside the battle window.
        try:
            cursor = GUI.mcursor()
            if not cursor.inWindow:
                return
            mx, my = cursor.position
        except Exception:
            return
        px, py = self._cursor_to_screen_pixels(mx, my)
        if not RENDERER.is_point_over_hud(px, py):
            _drag_debug_log('%s miss: raw=(%.2f, %.2f) px=(%.1f, %.1f)' % (reason, mx, my, px, py))
            return
        self._drag_start_px = px
        self._drag_start_py = py
        self._drag_offset_x_key, self._drag_offset_y_key = _get_active_offset_keys()
        self._drag_start_offset_x = _clamp(
            _to_float(SETTINGS.get(self._drag_offset_x_key, SETTINGS.get('offset_x', DEFAULT_SETTINGS['offset_x'])),
                     DEFAULT_SETTINGS['offset_x']),
            -0.5, 0.5
        )
        self._drag_start_offset_y = _clamp(
            _to_float(SETTINGS.get(self._drag_offset_y_key, SETTINGS.get('offset_y', DEFAULT_SETTINGS['offset_y'])),
                     DEFAULT_SETTINGS['offset_y']),
            -0.5, 0.5
        )
        self._dragging = True
        _drag_debug_log(
            'drag start by %s raw=(%.2f, %.2f) px=(%.1f, %.1f) mode_keys=(%s,%s) start_offset=(%.4f,%.4f)' % (
                reason, mx, my, px, py,
                self._drag_offset_x_key, self._drag_offset_y_key,
                self._drag_start_offset_x, self._drag_start_offset_y
            ),
            force=True
        )

    @staticmethod
    def _cursor_to_screen_pixels(mx, my):
        """
        Normalize GUI.mcursor() position to absolute screen pixels.
        Some clients return clip-space (-1..1), others return pixel coords.
        """
        if BigWorld is None:
            return float(mx), float(my)
        try:
            sw = max(1.0, float(BigWorld.screenWidth()))
            sh = max(1.0, float(BigWorld.screenHeight()))
        except Exception:
            return float(mx), float(my)

        fx = float(mx)
        fy = float(my)
        if -1.5 <= fx <= 1.5 and -1.5 <= fy <= 1.5:
            px = (fx + 1.0) * 0.5 * sw
            # GUI.mcursor normalized Y is client-dependent; on CN client it behaves as +Y up.
            # Convert to screen pixels where +Y is down.
            py = (1.0 - fy) * 0.5 * sh
            return px, py
        return fx, fy

    def _on_key_down(self, event):
        if self._left_down or not self._is_left_mouse(event):
            return
        # A miss consumes this press too, even if the pointer later crosses the HUD.
        self._left_down = True
        if SETTINGS.get('enabled', True) and event.isCtrlDown():
            self._try_begin_drag('keydown')

    def _on_key_up(self, event):
        if self._is_left_mouse(event):
            self._left_down = False
            self.end_drag(save=True)
            return
        if not self._dragging:
            return
        try:
            if not event.isCtrlDown():
                _drag_debug_log('drag end by keyup(ctrl)', force=True)
                self.end_drag(save=True)
        except Exception:
            pass

    def end_drag(self, save=True):
        if not self._dragging:
            return
        self._dragging = False
        _drag_debug_log('drag end save=%r offset=(%.4f, %.4f)' % (save, SETTINGS.get('offset_x', 0.0), SETTINGS.get('offset_y', 0.0)), force=True)
        if save:
            try:
                save_config()
            except Exception:
                LOG_CURRENT_EXCEPTION()
            # Do not call apply_runtime_settings() here: it invokes RENDERER.hide(), which deletes
            # guiflash labels; update_display may be throttled so the HUD stays gone until the next
            # unthrottled tick — looks like drag broke and blocks further drags.
            global _last_display_update_time
            _last_display_update_time = None
            try:
                RENDERER.apply_settings()
                RENDERER.update(_last_hud_dispersion, _last_hud_aim_time)
            except Exception:
                LOG_CURRENT_EXCEPTION()
        self._drag_start_px = None
        self._drag_start_py = None

    def on_mouse_delta(self, dx, dy):
        if self._dragging and (SETTINGS['disable_dragging'] or not SETTINGS['enabled']):
            self.end_drag(save=False)
        if not self._is_left_pressed():
            self._left_down = False
            if self._dragging:
                self.end_drag(save=True)
            return
        # Some clients omit onKeyDown. Only the first observed sample can start a drag.
        if not self._left_down:
            self._left_down = True
            if SETTINGS.get('enabled', True) and self._is_ctrl_pressed():
                self._try_begin_drag('delta')
            return
        if not self._dragging:
            return
        try:
            cursor = GUI.mcursor()
        except Exception:
            _drag_debug_log('delta skipped: GUI.mcursor unavailable')
            return
        if not cursor.inWindow:
            _drag_debug_log('delta skipped: cursor not in window')
            return

        try:
            sw = max(1, int(BigWorld.screenWidth()))
            sh = max(1, int(BigWorld.screenHeight()))
        except Exception:
            return
        try:
            mx_now, my_now = cursor.position
            px_now, py_now = self._cursor_to_screen_pixels(mx_now, my_now)
            if self._drag_start_px is None or self._drag_start_py is None:
                self._drag_start_px = px_now
                self._drag_start_py = py_now
            delta_px = px_now - self._drag_start_px
            delta_py = py_now - self._drag_start_py
            new_x = self._drag_start_offset_x + (delta_px / float(sw))
            new_y = self._drag_start_offset_y + (delta_py / float(sh))
        except Exception:
            # Fallback to delta integration when cursor absolute position is unavailable.
            new_x = _to_float(SETTINGS.get(self._drag_offset_x_key, SETTINGS.get('offset_x', 0.0)), 0.0) + (float(dx) / float(sw))
            new_y = _to_float(SETTINGS.get(self._drag_offset_y_key, SETTINGS.get('offset_y', 0.0)), 0.0) + (float(dy) / float(sh))
        _set_offsets_for_keys(self._drag_offset_x_key, self._drag_offset_y_key, new_x, new_y)
        _drag_debug_log('delta move dx=%.3f dy=%.3f -> offset=(%.4f, %.4f)' % (
            dx, dy, SETTINGS.get(self._drag_offset_x_key, 0.0), SETTINGS.get(self._drag_offset_y_key, 0.0)
        ))
        try:
            RENDERER.update(_last_hud_dispersion, _last_hud_aim_time)
        except Exception:
            LOG_CURRENT_EXCEPTION()


_HUD_DRAG = _HudDragController()


def apply_runtime_settings():
    global _last_display_update_time
    try:
        _last_display_update_time = None
        if SETTINGS['disable_dragging'] or not SETTINGS['enabled']:
            _HUD_DRAG.end_drag(save=False)
        RENDERER.apply_settings()
        if not _HUD_DRAG._dragging:
            RENDERER.hide()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def _try_get_player():
    if BigWorld is None:
        return None
    try:
        return BigWorld.player()
    except Exception:
        return None


def _get_bigworld_entity(entity_id):
    if BigWorld is None or entity_id is None:
        return None
    try:
        entity_getter = getattr(BigWorld, 'entity', None)
        if callable(entity_getter):
            return entity_getter(entity_id)
    except Exception:
        pass
    try:
        entities = getattr(BigWorld, 'entities', None)
        if entities is not None:
            return entities.get(entity_id)
    except Exception:
        pass
    return None


def _is_avatar_vehicle_alive(avatar):
    if avatar is None:
        return False
    try:
        alive = getattr(avatar, 'isVehicleAlive', None)
        if alive is not None:
            if callable(alive):
                return bool(alive())
            return bool(alive)
    except Exception:
        pass
    try:
        vehicle = _get_bigworld_entity(getattr(avatar, 'playerVehicleID', None))
        if vehicle is not None:
            is_alive = getattr(vehicle, 'isAlive', None)
            if callable(is_alive):
                return bool(is_alive())
            health = getattr(vehicle, 'health', None)
            if health is not None:
                return float(health) > 0.0
    except Exception:
        pass
    return True


def _health_update_means_dead(health, is_crew_active):
    try:
        if float(health) <= 0.0:
            return True
    except Exception:
        pass
    return is_crew_active in (False, 0)


def _is_player_vehicle_update(avatar, vehicle_id):
    try:
        return vehicle_id == getattr(avatar, 'playerVehicleID', None)
    except Exception:
        return False


def _clear_own_vehicle_hud():
    try:
        _HUD_DRAG.end_drag(save=True)
        _reset_aiming_runtime()
        reset_floor_tracker()
        RENDERER.destroy()
    except Exception:
        LOG_CURRENT_EXCEPTION()


def calculate_aim_time_remaining(avatar, dispersion_result, turret_rotation_speed, with_shot):
    """
    Remaining time to converge from current reticle dispersion (result[0]) to
    stationary ideal dispersion:
      ideal = detailedDescriptor.gun.shotDispersionAngle * dispersionInfo[0] * currentDualAccuracyFactor
      time  = aimingTime * ln(result[0] / ideal)
    """
    if BigWorld is None or avatar is None or dispersion_result is None:
        return 0.0

    try:
        if not hasattr(dispersion_result, '__len__') or len(dispersion_result) < 1:
            return 0.0

        vehicle_id = getattr(avatar, 'playerVehicleID', None)
        same_vehicle = (AIMING_RUNTIME['vehicle_id'] == vehicle_id)
        aiming_time = AIMING_RUNTIME['aiming_time'] if same_vehicle else 0.0
        if aiming_time <= 0.0:
            aiming_time = _caphhh_resolve_aiming_time_seconds(avatar)
        if aiming_time <= 0.0:
            _aiming_debug_log('aiming_time<=0 di=%r runtime=%r' % (_caphhh_get_dispersion_info(avatar), AIMING_RUNTIME))
            return 0.0

        ideal = _caphhh_ideal_dispersion(avatar)
        if (ideal is None or ideal <= 0.0) and same_vehicle:
            ideal = AIMING_RUNTIME['ideal_dispersion']
        if ideal is None or ideal <= 0.0:
            _aiming_debug_log('ideal<=0 di=%r runtime=%r' % (_caphhh_get_dispersion_info(avatar), AIMING_RUNTIME))
            return 0.0

        current_angle = float(dispersion_result[0])
        aim_remaining = _caphhh_compute_aim_time(aiming_time, current_angle, ideal)
        _aiming_debug_log('di=%r ideal=%r aiming_time=%r current=%r remain=%r turret=%r with_shot=%r runtime=%r' % (
            _caphhh_get_dispersion_info(avatar),
            ideal,
            aiming_time,
            current_angle,
            aim_remaining,
            turret_rotation_speed,
            with_shot,
            AIMING_RUNTIME
        ))
        return aim_remaining
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return 0.0


def update_display(avatar, dispersion, aim_time_remaining):
    if avatar is None:
        return

    player = _try_get_player()
    if player is not None and avatar is not player:
        return
    if not _is_avatar_vehicle_alive(avatar):
        _clear_own_vehicle_hud()
        return

    interval = SETTINGS.get('display_update_interval', DEFAULT_SETTINGS['display_update_interval'])
    if interval <= 0.0:
        RENDERER.update(dispersion, aim_time_remaining)
        return

    global _last_display_update_time
    now = _now_display_clock()
    if _last_display_update_time is not None:
        if now - _last_display_update_time < interval:
            return
    _last_display_update_time = now

    RENDERER.update(dispersion, aim_time_remaining)


def _caphhh_positional(args, kwargs, index, name, default=None):
    """Read a client call argument by position, falling back to its keyword name."""
    if len(args) > index:
        return args[index]
    return kwargs.get(name, default)


def hook_get_own_vehicle_shot_dispersion_angle(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        turret_rotation_speed = _caphhh_positional(args, kwargs, 0, 'turretRotationSpeed', 0.0)
        with_shot = _caphhh_positional(args, kwargs, 1, 'withShot', 0)
        if not _is_avatar_vehicle_alive(self):
            _clear_own_vehicle_hud()
            return result
        current_dispersion = float(result[0]) * 100.0
        aim_time_remaining = calculate_aim_time_remaining(self, result, turret_rotation_speed, with_shot)
        global _last_hud_dispersion, _last_hud_aim_time
        _last_hud_dispersion = current_dispersion
        _last_hud_aim_time = aim_time_remaining
        update_display(self, current_dispersion, aim_time_remaining)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_update_vehicle_health(original, self, *args, **kwargs):
    try:
        vehicle_id = _caphhh_positional(args, kwargs, 0, 'vehicleID')
        health = _caphhh_positional(args, kwargs, 1, 'health')
        is_crew_active = _caphhh_positional(args, kwargs, 3, 'isCrewActive')
        if _is_player_vehicle_update(self, vehicle_id) and _health_update_means_dead(health, is_crew_active):
            _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def hook_update_targeting_info(original, self, *args, **kwargs):
    # Argument order:
    #   WG 2.4.x (wot-eu / wot-cn Avatar.py:1421):
    #     entityId, turretYaw, gunPitch, maxTurretRotationSpeed, maxGunRotationSpeed,
    #     shotDispMultiplierFactor, gunShotDispersionFactorsTurretRotation,
    #     chassisShotDispersionFactorsMovement, chassisShotDispersionFactorsRotation,
    #     gunShotDispersionFactorsAfterShot, aimingTime
    #   Lesta (mt-ru Avatar.py:1347):
    #     entityId, turretYaw, gunPitch, maxTurretRotationSpeed, maxGunRotationSpeed,
    #     shotDispMultiplierFactor, gunShotDispersionFactorsAfterShot,
    #     gunShotDispersionFactorsTurretRotation, chassisShotDispersionFactorsMovement,
    #     chassisShotDispersionFactorsRotation, aimingTime
    # In both clients, entityId is [0], shotDispMultiplierFactor is [5], aimingTime is [10].
    result = original(self, *args, **kwargs)
    try:
        entityId = _caphhh_positional(args, kwargs, 0, 'entityId')
        shotDispMultiplierFactor = _caphhh_positional(args, kwargs, 5, 'shotDispMultiplierFactor')
        aimingTime = _caphhh_positional(args, kwargs, 10, 'aimingTime')
        if entityId != getattr(self, 'playerVehicleID', None):
            return result

        di = _caphhh_get_dispersion_info(self)
        atime = _caphhh_to_positive_float(aimingTime)
        detected_idx = _caphhh_detect_aiming_time_index(di, atime)
        if detected_idx is not None:
            AIMING_RUNTIME['aiming_time_index'] = detected_idx

        if atime is None and di is not None:
            cached_idx = AIMING_RUNTIME.get('aiming_time_index')
            indices = (detected_idx,) if detected_idx in (4, 5) else (
                (cached_idx,) if cached_idx in (4, 5) else (5, 4)
            )
            for idx in indices:
                if len(di) > idx:
                    candidate = _caphhh_to_positive_float(di[idx])
                    if candidate is not None:
                        atime = candidate
                        break

        mult = _caphhh_to_positive_float(shotDispMultiplierFactor)
        if mult is None and di is not None and len(di) > 0:
            mult = _caphhh_to_positive_float(di[0])

        descr = _caphhh_get_vehicle_descriptor(self)
        gun = getattr(descr, 'gun', None) if descr is not None else None
        base = _caphhh_to_positive_float(_caphhh_get_value(gun, 'shotDispersionAngle')) if gun is not None else None

        if AIMING_RUNTIME['vehicle_id'] != entityId:
            AIMING_RUNTIME['vehicle_id'] = entityId
            AIMING_RUNTIME['ideal_dispersion'] = None
            AIMING_RUNTIME['mult_factor'] = None
            AIMING_RUNTIME['aiming_time'] = 0.0
        if atime is not None:
            AIMING_RUNTIME['aiming_time'] = atime
        if mult is not None:
            AIMING_RUNTIME['mult_factor'] = mult
        if base is not None and mult is not None:
            AIMING_RUNTIME['ideal_dispersion'] = base * mult

        _aiming_debug_log('updateTargetingInfo di=%r base=%r arg_mult=%r arg_aim=%r cached_mult=%r cached_aim=%r runtime=%r' % (
            di,
            base,
            shotDispMultiplierFactor,
            aimingTime,
            mult,
            atime,
            AIMING_RUNTIME
        ))
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_on_become_player(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        _reset_aiming_runtime()
        reset_floor_tracker()
        RENDERER.ensure()
        RENDERER.hide()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def hook_on_become_non_player(original, self, *args, **kwargs):
    try:
        _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def hook_destroy(original, self, *args, **kwargs):
    try:
        player = _try_get_player()
        if self is player:
            _clear_own_vehicle_hud()
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return original(self, *args, **kwargs)


def _caphhh_mouse_deltas(args, kwargs):
    """
    Mouse deltas from an AvatarInputHandler.handleMouseEvent call.

    Client <= 2.3.1: handleMouseEvent(self, dx, dy, dz)
    Client >= 2.4.0: handleMouseEvent(self, event), deltas on event.dx/.dy/.dz
                     (wot-src sources/res/scripts/client/AvatarInputHandler/__init__.py:387)
    """
    if len(args) >= 3:
        raw = args[0], args[1], args[2]
    elif args or 'event' in kwargs:
        event = args[0] if args else kwargs['event']
        raw = (
            getattr(event, 'dx', None),
            getattr(event, 'dy', None),
            getattr(event, 'dz', None),
        )
    else:
        raw = kwargs.get('dx'), kwargs.get('dy'), kwargs.get('dz')

    if raw[0] is None and raw[1] is None and raw[2] is None:
        return None
    try:
        return tuple(0.0 if value is None else float(value) for value in raw)
    except (TypeError, ValueError):
        return None


def hook_avatar_handle_mouse_event(original, self, *args, **kwargs):
    result = original(self, *args, **kwargs)
    try:
        deltas = _caphhh_mouse_deltas(args, kwargs)
        if deltas is None:
            _drag_debug_log('handleMouseEvent unknown signature args=%r kwargs=%r' % (args, kwargs))
            return result
        dx, dy, dz = deltas
        _drag_debug_log('handleMouseEvent dx=%.3f dy=%.3f dz=%.3f dragging=%r ctrl=%r lmb=%r' % (
            dx, dy, dz, _HUD_DRAG._dragging, _HUD_DRAG._is_ctrl_pressed(), _HUD_DRAG._is_left_pressed()
        ))
        _HUD_DRAG.on_mouse_delta(dx, dy)
    except Exception:
        LOG_CURRENT_EXCEPTION()
    return result


def make_checkbox(title, variable_name, default_value, tooltip=''):
    if templates is None:
        return None
    try:
        return templates.createCheckbox(title, variable_name, default_value, tooltip=tooltip)
    except Exception:
        return None


def make_dropdown(title, variable_name, options, default_value, tooltip=''):
    if templates is None:
        return None
    try:
        return templates.createDropdown(title, variable_name, options, default_value, tooltip=tooltip)
    except Exception:
        return None


def _try_template_calls(method_name, variants, kwargs=None):
    if templates is None or not hasattr(templates, method_name):
        return None
    method = getattr(templates, method_name)
    kwargs = kwargs or {}
    for args in variants:
        try:
            return method(*args, **kwargs)
        except Exception:
            continue
    return None


def make_slider(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    format_string = '%.2f' if step < 1 else '%d'
    variants = (
        (title, variable_name, minimum, maximum, default_value, step),
        (title, variable_name, default_value, minimum, maximum, step),
        (title, variable_name, minimum, maximum, step, default_value),
        (title, variable_name, minimum, maximum, default_value),
    )
    return _try_template_calls(
        'createSlider',
        variants,
        {'format': format_string, 'tooltip': tooltip}
    )


def _make_option_label(value):
    if isinstance(value, float):
        if abs(value) < 0.0005:
            value = 0.0
        if abs(value - int(round(value))) < 0.0005:
            return str(int(round(value)))
        return ('%.3f' % value).rstrip('0').rstrip('.')
    return str(value)


def _find_option_index(options, current_value):
    for index, option in enumerate(options):
        if isinstance(option, float):
            if abs(option - float(current_value)) < 0.0005:
                return index
        elif option == current_value:
            return index
    return 0


def make_option_dropdown(title, variable_name, current_value, tooltip=''):
    options = SETTING_OPTIONS.get(variable_name, [])
    labels = [_make_option_label(value) for value in options]
    default_index = _find_option_index(options, current_value)
    return make_dropdown(title, variable_name, labels, default_index, tooltip=tooltip)


def make_mods_color_choice(title, variable_name, default_hex, tooltip=''):
    return {
        'type': 'ColorChoice',
        'text': title,
        'varName': variable_name,
        'value': default_hex,
        'tooltip': tooltip,
    }


def make_mods_slider_dict(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    return {
        'type': 'Slider',
        'text': title,
        'varName': variable_name,
        'value': default_value,
        'minimum': minimum,
        'maximum': maximum,
        'snapInterval': step,
        'format': '{{value}}',
        'tooltip': tooltip,
    }


def make_mods_checkbox_dict(title, variable_name, default_value, tooltip=''):
    return {
        'type': 'CheckBox',
        'text': title,
        'varName': variable_name,
        'value': default_value,
        'tooltip': tooltip,
    }


def make_stepper(title, variable_name, default_value, minimum, maximum, step, tooltip=''):
    variants = (
        (title, variable_name, default_value, minimum, maximum, step),
        (title, variable_name, minimum, maximum, default_value, step),
        (title, variable_name, range(minimum, maximum + 1, step), default_value),
    )
    control = _try_template_calls('createStepper', variants, {'tooltip': tooltip})
    if control is None:
        options = [str(value) for value in range(minimum, maximum + 1, step)]
        default_index = int(_clamp(default_value - minimum, 0, len(options) - 1))
        control = make_dropdown(title, variable_name, options, default_index, tooltip=tooltip)
    return control


def build_settings_template():
    controls = []
    for key in ('disable_dragging', 'show_dispersion', 'show_aim_time', 'debug_aim_logging', 'debug_drag_logging'):
        controls.append(make_checkbox(_TEXT[key], key, SETTINGS[key]))
    for key in ('font_size', 'font_name', 'decimal_dispersion', 'decimal_aim_time', 'line_spacing', 'display_update_interval'):
        controls.append(make_option_dropdown(_TEXT[key], key, SETTINGS[key]))
    controls.append(make_mods_color_choice(
        _TEXT['text_color_hex'], 'text_color_hex', SETTINGS['text_color_hex'], tooltip=_TEXT['text_color_hex_tip'],
    ))
    controls.append(make_mods_slider_dict(
        _TEXT['text_alpha'], 'text_alpha', SETTINGS['text_alpha'], 0.0, 1.0, 0.01, tooltip=_TEXT['text_alpha_tip'],
    ))
    controls.append(make_mods_checkbox_dict(
        _TEXT['text_shadow'], 'text_shadow', SETTINGS['text_shadow'], tooltip=_TEXT['text_shadow_tip'],
    ))
    controls.append(make_mods_slider_dict(
        _TEXT['text_shadow_alpha'], 'text_shadow_alpha', SETTINGS['text_shadow_alpha'],
        0.0, 1.0, 0.01, tooltip=_TEXT['text_shadow_alpha_tip'],
    ))

    filtered_controls = [control for control in controls if control is not None]
    mid = (len(filtered_controls) + 1) // 2
    template = {
        'modDisplayName': MOD_NAME,
        'enabled': SETTINGS['enabled'],
        'column1': filtered_controls[:mid],
        'column2': filtered_controls[mid:],
    }
    if _using_aslain:
        template.update(
            modAuthor='Caph-dev',
            modVersion=MOD_VERSION,
            modUrl='https://github.com/Caph-dev/Realtime-Dispersion-Aim-Time-Remaining',
        )
    return template


def _resolve_font_name(new_settings):
    font_value = new_settings.get('font_name', SETTINGS['font_name'])
    if isinstance(font_value, INTEGER_TYPES):
        font_index = int(_clamp(font_value, 0, len(DEFAULT_FONT_CHOICES) - 1))
        return DEFAULT_FONT_CHOICES[font_index]
    if isinstance(font_value, STRING_TYPES) and font_value in DEFAULT_FONT_CHOICES:
        return font_value
    return SETTINGS['font_name']


def normalize_settings_payload(raw_settings):
    normalized = copy.deepcopy(raw_settings) if isinstance(raw_settings, dict) else {}
    for variable_name, options in SETTING_OPTIONS.items():
        if variable_name not in normalized:
            continue
        raw_value = normalized[variable_name]
        if variable_name == 'font_name':
            normalized['font_name'] = _resolve_font_name(normalized)
            continue
        if isinstance(raw_value, INTEGER_TYPES):
            option_index = int(_clamp(raw_value, 0, len(options) - 1))
            normalized[variable_name] = options[option_index]
    if 'font_name' in normalized:
        normalized['font_name'] = _resolve_font_name(normalized)
    if 'text_color_hex' in normalized:
        v = normalized['text_color_hex']
        if isinstance(v, STRING_TYPES):
            if _hex_string_to_rgb_three(v) is None:
                del normalized['text_color_hex']
        elif isinstance(v, INTEGER_TYPES):
            del normalized['text_color_hex']
    if 'text_alpha' in normalized:
        try:
            normalized['text_alpha'] = float(normalized['text_alpha'])
        except Exception:
            del normalized['text_alpha']
    if 'text_shadow_alpha' in normalized:
        try:
            normalized['text_shadow_alpha'] = float(normalized['text_shadow_alpha'])
        except Exception:
            del normalized['text_shadow_alpha']
    if 'text_shadow' in normalized:
        normalized['text_shadow'] = _to_bool(normalized['text_shadow'], DEFAULT_SETTINGS['text_shadow'])
    return normalized


def on_settings_changed(linkage, new_settings):
    global SETTINGS
    if linkage != MOD_ID or not isinstance(new_settings, dict):
        return

    patched_settings = copy.deepcopy(SETTINGS)
    patched_settings.update(_without_position_settings(normalize_settings_payload(new_settings)))
    SETTINGS = sanitize_settings(patched_settings)
    save_config()
    apply_runtime_settings()


def register_mod_settings():
    global SETTINGS_TEMPLATE, g_modsSettingsApi, templates, _using_aslain
    if _using_aslain:
        try:
            can_open = getattr(g_modsSettingsApi, 'canOpenWindow', None)
            if can_open is None or can_open():
                SETTINGS_TEMPLATE = build_settings_template()
                saved_settings = g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed)
                if saved_settings:
                    on_settings_changed(MOD_ID, saved_settings)
                log('Aslain Mod Menu registered.')
                return
        except Exception:
            LOG_CURRENT_EXCEPTION()

        # Aslain can also own the compatibility import. Do not retry the same provider.
        native_api = g_modsSettingsApi
        g_modsSettingsApi, templates = _legacy_settings_api()
        _using_aslain = False
        if g_modsSettingsApi is native_api:
            g_modsSettingsApi, templates = None, None

    if g_modsSettingsApi is None or templates is None:
        return

    SETTINGS_TEMPLATE = build_settings_template()
    try:
        saved_settings = g_modsSettingsApi.getModSettings(MOD_ID, SETTINGS_TEMPLATE)
    except Exception:
        saved_settings = None

    if saved_settings:
        on_settings_changed(MOD_ID, saved_settings)
        try:
            g_modsSettingsApi.registerCallback(MOD_ID, on_settings_changed)
        except Exception:
            pass
        log('ModSettingsAPI settings loaded.')
        return

    try:
        api_settings = g_modsSettingsApi.setModTemplate(MOD_ID, SETTINGS_TEMPLATE, on_settings_changed)
        if api_settings:
            on_settings_changed(MOD_ID, api_settings)
        log('ModSettingsAPI template registered.')
    except Exception:
        LOG_CURRENT_EXCEPTION()


def show_mod_settings_window():
    try:
        from helpers import dependency
        from gui.modsSettingsApi.skeleton import IModsSettingsApiInternal
        from gui.modsSettingsApi.view import loadView
        loadView(dependency.instance(IModsSettingsApiInternal))
    except Exception:
        LOG_CURRENT_EXCEPTION()


def register_mods_list():
    try:
        from gui.modsListApi import g_modsListApi
    except ImportError:
        return

    try:
        g_modsListApi.addModification(
            id=MOD_ID,
            name=MOD_NAME,
            description=_TEXT['mod_desc'],
            icon='',
            enabled=True,
            login=False,
            lobby=True,
            callback=show_mod_settings_window,
        )
    except Exception:
        LOG_CURRENT_EXCEPTION()
        return
    log('ModsListAPI registered.')


def install_hooks():
    global HOOKS_INSTALLED
    if HOOKS_INSTALLED:
        return

    install_hook(PlayerAvatar, 'getOwnVehicleShotDispersionAngle', hook_get_own_vehicle_shot_dispersion_angle)
    install_hook(PlayerAvatar, 'updateTargetingInfo', hook_update_targeting_info)
    install_hook(PlayerAvatar, 'updateVehicleHealth', hook_update_vehicle_health)
    install_hook(PlayerAvatar, 'onBecomePlayer', hook_on_become_player)
    install_hook(PlayerAvatar, 'onBecomeNonPlayer', hook_on_become_non_player)
    install_hook(PlayerAvatar, 'destroy', hook_destroy)
    if AvatarInputHandler is not None:
        install_hook(AvatarInputHandler, 'handleMouseEvent', hook_avatar_handle_mouse_event)
    HOOKS_INSTALLED = True


def init():
    # The game imports this module and then calls init(), so the module level
    # init() call below would otherwise run the whole setup twice.
    global MOD_INITIALIZED
    if MOD_INITIALIZED:
        return
    MOD_INITIALIZED = True

    load_config()
    install_hooks()
    _HUD_DRAG.install()
    register_mod_settings()
    # Aslain lists the template itself. The Mods List callback opens the legacy window.
    if not _using_aslain and g_modsSettingsApi is not None:
        register_mods_list()
    apply_runtime_settings()
    log('Loaded successfully.')


def fini():
    global MOD_INITIALIZED
    if not MOD_INITIALIZED:
        return
    MOD_INITIALIZED = False

    try:
        _HUD_DRAG.uninstall()
        _reset_aiming_runtime()
        RENDERER.destroy()
    finally:
        log('Unloaded.')


init()
