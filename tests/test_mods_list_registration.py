import importlib.util
import json
import os
import sys
import tempfile
import types
import unittest


REPO_ROOT = os.path.dirname(os.path.dirname(__file__))
MODULE_PATH = os.path.join(
    REPO_ROOT,
    'python',
    'gui',
    'mods',
    'mod_caphhh_current_acc_and_aim_time.py',
)


def load_mod_module():
    temp_dir = tempfile.TemporaryDirectory()
    old_cwd = os.getcwd()
    os.chdir(temp_dir.name)
    try:
        spec = importlib.util.spec_from_file_location('test_mod_under_test', MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.CONFIG_RELATIVE_PATH = os.path.join(temp_dir.name, module.CONFIG_RELATIVE_PATH)
        module.LEGACY_CONFIG_RELATIVE_PATHS = tuple(
            os.path.join(temp_dir.name, path) for path in module.LEGACY_CONFIG_RELATIVE_PATHS
        )
    finally:
        os.chdir(old_cwd)
    return module, temp_dir


class _FakeModsListApi(object):
    """Mirrors the parameter validation of poliroid ModsListApi 1.7.x."""

    MANDATORY = ('name', 'description', 'enabled', 'login', 'lobby', 'callback')

    def __init__(self):
        self.modifications = {}
        self.errors = []

    def addModification(self, id=None, name=None, description=None, icon=None,
                        enabled=None, login=None, lobby=None, callback=None):
        arguments = {
            'id': id, 'name': name, 'description': description, 'icon': icon,
            'enabled': enabled, 'login': login, 'lobby': lobby, 'callback': callback,
        }
        if any(arguments[key] is None for key in self.MANDATORY):
            self.errors.append(
                'Method @addModification requires mandatory parameters [%s]' % ', '.join(self.MANDATORY)
            )
            return
        self.modifications[id] = arguments


def install_fake_mods_list_api(test_case):
    api = _FakeModsListApi()
    package = types.ModuleType('gui')
    package.__path__ = []
    submodule = types.ModuleType('gui.modsListApi')
    submodule.g_modsListApi = api
    package.modsListApi = submodule

    saved = {name: sys.modules.get(name) for name in ('gui', 'gui.modsListApi')}

    def restore():
        for name, value in saved.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value

    test_case.addCleanup(restore)
    sys.modules['gui'] = package
    sys.modules['gui.modsListApi'] = submodule
    return api


class _SettingsMenu(object):
    def __init__(self, saved=None):
        self.saved = saved
        self.panels = {}
        self.callbacks = {}

    def setModTemplate(self, linkage, template, callback):
        self.panels[linkage] = template
        self.callbacks[linkage] = callback
        return self.saved

    def getModSettings(self, linkage, template):
        return self.saved

    def registerCallback(self, linkage, callback):
        self.callbacks[linkage] = callback


def install_settings_menu(test_case, name, menu):
    previous = sys.modules.get(name)
    if previous is None:
        test_case.addCleanup(sys.modules.pop, name, None)
    else:
        test_case.addCleanup(sys.modules.__setitem__, name, previous)
    provider = types.ModuleType(name)
    provider.g_modsSettingsApi = menu
    provider.templates = types.SimpleNamespace(
        createCheckbox=lambda title, key, value, **kw: {'varName': key, 'value': value},
        createDropdown=lambda title, key, options, value, **kw: {'varName': key, 'value': value},
    )
    sys.modules[name] = provider


class SettingsProviderTests(unittest.TestCase):
    def setUp(self):
        self.mods_list = install_fake_mods_list_api(self)

    def load(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        return module

    def test_native_panel_owns_settings_when_both_menus_are_installed(self):
        native = _SettingsMenu({'disable_dragging': True, 'show_aim_time': False})
        legacy = _SettingsMenu({'show_aim_time': True})
        install_settings_menu(self, 'gui.aslainMenu', native)
        install_settings_menu(self, 'gui.modsSettingsApi', legacy)
        module = self.load()
        panel = native.panels[module.MOD_ID]
        self.assertEqual(panel['modVersion'], module.MOD_VERSION)
        self.assertEqual(panel['modAuthor'], 'Caph-dev')
        self.assertIn('disable_dragging', [c['varName'] for c in panel['column1'] + panel['column2']])
        self.assertTrue(module.SETTINGS['disable_dragging'])
        self.assertFalse(module.SETTINGS['show_aim_time'])
        self.assertFalse(legacy.callbacks)
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)

    def test_aslain_only_applies_changes_and_keeps_dragged_positions(self):
        native = _SettingsMenu()
        install_settings_menu(self, 'gui.aslainMenu', native)
        module = self.load()
        module.SETTINGS.update(offset_x_arcade=0.15, offset_y_sniper=-0.1)
        native.callbacks[module.MOD_ID](module.MOD_ID, {
            'enabled': False, 'disable_dragging': True, 'offset_x_arcade': 0, 'offset_y_sniper': 0,
        })
        with open(module.CONFIG_RELATIVE_PATH) as config:
            saved = json.load(config)
        self.assertFalse(saved['enabled'])
        self.assertTrue(saved['disable_dragging'])
        self.assertEqual(saved['offset_x_arcade'], 0.15)
        self.assertEqual(saved['offset_y_sniper'], -0.1)

    def test_unavailable_gameface_uses_original_menu_and_mods_list(self):
        native, legacy = _SettingsMenu(), _SettingsMenu()
        native.canOpenWindow = lambda: False
        install_settings_menu(self, 'gui.aslainMenu', native)
        install_settings_menu(self, 'gui.modsSettingsApi', legacy)
        module = self.load()
        self.assertFalse(native.panels)
        self.assertIn(module.MOD_ID, self.mods_list.modifications)
        self.assertNotIn('modAuthor', legacy.panels[module.MOD_ID])
        legacy.callbacks[module.MOD_ID](module.MOD_ID, {'show_dispersion': False})
        self.assertFalse(module.SETTINGS['show_dispersion'])

    def test_legacy_alias_cannot_register_unavailable_aslain_twice(self):
        menu = _SettingsMenu()
        menu.canOpenWindow = lambda: False
        install_settings_menu(self, 'gui.aslainMenu', menu)
        install_settings_menu(self, 'gui.modsSettingsApi', menu)
        module = self.load()
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)
        self.assertFalse(menu.panels)

    def test_json_without_either_menu_survives_reload(self):
        module = self.load()
        with open(module.CONFIG_RELATIVE_PATH, 'w') as config:
            json.dump({'disable_dragging': True, 'offset_x_sniper': 0.25}, config)
        module.fini()
        module.init()
        self.assertTrue(module.SETTINGS['disable_dragging'])
        self.assertEqual(module.SETTINGS['offset_x_sniper'], 0.25)
        self.assertNotIn(module.MOD_ID, self.mods_list.modifications)


class ModsListRegistrationTests(unittest.TestCase):
    def test_registration_passes_all_mandatory_parameters(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        api = install_fake_mods_list_api(self)

        module.register_mods_list()

        self.assertEqual(api.errors, [])
        self.assertIn(module.MOD_ID, api.modifications)
        registered = api.modifications[module.MOD_ID]
        self.assertEqual(registered['name'], module.MOD_NAME)
        self.assertTrue(registered['lobby'])
        self.assertTrue(callable(registered['callback']))

    def test_mod_list_description_uses_client_language_on_startup(self):
        api = install_fake_mods_list_api(self)
        install_settings_menu(self, 'gui.modsSettingsApi', _SettingsMenu())
        previous = sys.modules.get('helpers')
        if previous is None:
            self.addCleanup(sys.modules.pop, 'helpers')
        else:
            self.addCleanup(sys.modules.__setitem__, 'helpers', previous)
        sys.modules['helpers'] = types.SimpleNamespace(getLanguageCode=lambda: 'fr')
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.assertIn('temps de visée restant', api.modifications[module.MOD_ID]['description'])

    def test_missing_mods_list_api_is_ignored(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        module.register_mods_list()

    def test_init_only_runs_once(self):
        install_fake_mods_list_api(self)
        install_settings_menu(self, 'gui.modsSettingsApi', _SettingsMenu())
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        calls = []
        module.register_mods_list = lambda: calls.append('registered')
        module.MOD_INITIALIZED = False

        module.init()
        module.init()

        self.assertEqual(calls, ['registered'])

    def test_fini_only_runs_once(self):
        module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)

        calls = []
        module.RENDERER.destroy = lambda: calls.append('destroyed')
        module.MOD_INITIALIZED = True

        module.fini()
        module.fini()

        self.assertEqual(calls, ['destroyed'])


if __name__ == '__main__':
    unittest.main()
