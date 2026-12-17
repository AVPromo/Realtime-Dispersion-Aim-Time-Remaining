import importlib.util
import math
import os
import tempfile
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
        spec = importlib.util.spec_from_file_location('test_mod_aim_time', MODULE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.CONFIG_RELATIVE_PATH = os.path.join(temp_dir.name, module.CONFIG_RELATIVE_PATH)
        module.LEGACY_CONFIG_RELATIVE_PATHS = tuple(
            os.path.join(temp_dir.name, path) for path in module.LEGACY_CONFIG_RELATIVE_PATHS
        )
    finally:
        os.chdir(old_cwd)
    return module, temp_dir


class _FakeBigWorld(object):
    def __init__(self, player, now=10.0):
        self._player = player
        self._now = now

    def player(self):
        return self._player

    def time(self):
        return self._now


class _FakeGun(object):
    def __init__(self, shot_dispersion_angle, aiming_time=2.0):
        self.shotDispersionAngle = shot_dispersion_angle
        self.aimingTime = aiming_time


class _FakeVehicleDescriptor(object):
    def __init__(self, shot_dispersion_angle, aiming_time=2.0):
        self.gun = _FakeGun(shot_dispersion_angle, aiming_time=aiming_time)


class _FakeDualAccuracy(object):
    def __init__(self, current_factor, full_factor=1.43):
        self.current_factor = current_factor
        self.full_factor = full_factor

    def getCurrentDualAccuracyFactor(self):
        return self.current_factor

    def getDualAccuracyFactor(self):
        return self.full_factor


class _FakeAvatar(object):
    def __init__(self, vehicle_id=7, shot_dispersion_angle=0.0036, aiming_time=2.0,
                 dispersion_info=None, detailed_descriptor=None):
        self.playerVehicleID = vehicle_id
        self.isVehicleAlive = True
        self.vehicleTypeDescriptor = (
            _FakeVehicleDescriptor(shot_dispersion_angle, aiming_time=aiming_time)
            if shot_dispersion_angle is not None else None
        )
        self._PlayerAvatar__dispersionInfo = dispersion_info
        self._detailed_descriptor = detailed_descriptor

    def _PlayerAvatar__getDetailedVehicleDescriptor(self):
        if self._detailed_descriptor is not None:
            return self._detailed_descriptor
        return self.vehicleTypeDescriptor


class AimTimeCalculationTests(unittest.TestCase):
    def setUp(self):
        self.module, temp_dir = load_mod_module()
        self.addCleanup(temp_dir.cleanup)
        self.module._GET_DUAL_ACCURACY = lambda: None

    def test_gun_with_disabled_legacy_get_counts_down_to_zero(self):
        class Gun(_FakeGun):
            def get(self, key, default=None):
                raise RuntimeError('Legacy access disabled')

        mult = 0.8317843079566956
        aiming_time = 2.1660869121551514
        di = [mult, 5.145161, 0.666189, 11.212784, 4.0, aiming_time]
        avatar = _FakeAvatar(dispersion_info=di)
        avatar.vehicleTypeDescriptor.gun = Gun(0.0036)
        self.module.BigWorld = _FakeBigWorld(avatar)
        ideal = 0.0036 * mult
        for ratio in (2.0, 1.5, 1.0):
            remaining = self.module.calculate_aim_time_remaining(
                avatar, [ideal * ratio, ideal], 0.0, 0)
            self.assertAlmostEqual(remaining, aiming_time * math.log(ratio))

        args = (7, 0.0, 0.0, 1.0, 1.0) + tuple(di)
        self.module.hook_update_targeting_info(lambda *_: None, avatar, *args)
        self.assertAlmostEqual(self.module.AIMING_RUNTIME['ideal_dispersion'], ideal)

    def test_stationary_fully_aimed_returns_zero(self):
        base = 0.0036
        mult = 0.85
        ideal = base * mult
        avatar = _FakeAvatar(
            shot_dispersion_angle=base,
            dispersion_info=[mult, 0.12, 0.18, 0.18, 4.0, 2.3],
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [ideal, ideal, ideal, ideal],
            0.0,
            0,
        )

        self.assertEqual(remaining, 0.0)

    def test_moving_or_turning_turret_measures_time_to_stationary_ideal(self):
        base = 0.0036
        mult = 0.9
        stationary_ideal = base * mult
        moving_current = stationary_ideal * 2.5
        aiming_time = 2.4
        avatar = _FakeAvatar(
            shot_dispersion_angle=base,
            dispersion_info=[mult, 0.12, 0.2, 0.2, 4.0, aiming_time],
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        # At steady movement speed, Avatar.py clamps result[0] == result[1] > stationary_ideal.
        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [moving_current, moving_current, moving_current, moving_current],
            1.2,
            0,
        )

        self.assertAlmostEqual(remaining, aiming_time * math.log(2.5), places=6)

    def test_dual_accuracy_cooled_vehicle_reaches_zero_ignoring_outer_dual_acc_angle(self):
        base = 0.0028
        mult = 0.88
        cooled_ideal = base * mult
        dual_acc_factor = 1.43
        uncooled_floor = cooled_ideal * dual_acc_factor
        avatar = _FakeAvatar(
            shot_dispersion_angle=base,
            dispersion_info=[mult, 0.1, 0.18, 0.18, 4.0, 2.2],
        )
        self.module.BigWorld = _FakeBigWorld(avatar)
        self.module._GET_DUAL_ACCURACY = lambda: _FakeDualAccuracy(current_factor=1.0, full_factor=dual_acc_factor)

        # Fully aimed in cooled state: result[0] == cooled_ideal, while result[2] stays at uncooled_floor.
        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [cooled_ideal, cooled_ideal, uncooled_floor, uncooled_floor],
            0.0,
            0,
        )

        self.assertEqual(remaining, 0.0)

    def test_dual_accuracy_transitions_smoothly_from_uncooled_to_cooled(self):
        base = 0.0028
        mult = 0.88
        dual_acc_factor = 1.43
        aiming_time = 2.2
        cooled_ideal = base * mult
        uncooled_ideal = cooled_ideal * dual_acc_factor
        avatar = _FakeAvatar(
            shot_dispersion_angle=base,
            dispersion_info=[mult, 0.1, 0.18, 0.18, 4.0, aiming_time],
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        # Uncooled and fully aimed to uncooled floor -> 0.0s.
        dual_acc = _FakeDualAccuracy(current_factor=dual_acc_factor, full_factor=dual_acc_factor)
        self.module._GET_DUAL_ACCURACY = lambda: dual_acc
        uncooled_remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [uncooled_ideal, uncooled_ideal, uncooled_ideal, uncooled_ideal],
            0.0,
            0,
        )
        self.assertEqual(uncooled_remaining, 0.0)

        # Cooling finishes: factor drops to 1.0 while result[0] starts shrinking from uncooled_ideal.
        dual_acc.current_factor = 1.0
        cooling_remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [uncooled_ideal, cooled_ideal, uncooled_ideal, uncooled_ideal],
            0.0,
            0,
        )
        self.assertAlmostEqual(cooling_remaining, aiming_time * math.log(dual_acc_factor), places=6)

    def test_auto_shoot_gun_inflated_result_ideal_does_not_distort_stationary_ideal(self):
        base = 0.0038
        mult = 0.9
        stationary_ideal = base * mult
        # Auto-shoot gun inflates result[1] even when withShot == 0.
        inflated_ideal = stationary_ideal * 2.2
        current = stationary_ideal * 3.0
        aiming_time = 1.9
        avatar = _FakeAvatar(
            shot_dispersion_angle=base,
            dispersion_info=[mult, 0.1, 0.15, 0.15, 3.5, aiming_time],
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [current, inflated_ideal, current, inflated_ideal],
            0.0,
            0,
        )

        self.assertAlmostEqual(remaining, aiming_time * math.log(3.0), places=6)

    def test_siege_mode_uses_detailed_vehicle_descriptor(self):
        mult = 0.85
        aiming_time = 1.6
        travel_base = 0.0040
        siege_base = 0.0025
        siege_ideal = siege_base * mult
        current = siege_ideal * 1.5
        avatar = _FakeAvatar(
            shot_dispersion_angle=travel_base,
            dispersion_info=[mult, 0.08, 0.1, 0.1, 3.0, aiming_time],
            detailed_descriptor=_FakeVehicleDescriptor(siege_base, aiming_time=aiming_time),
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [current, siege_ideal, current, siege_ideal],
            0.0,
            0,
        )

        self.assertAlmostEqual(remaining, aiming_time * math.log(1.5), places=6)

    def test_lesta_dispersion_info_layout_uses_real_aiming_time_not_after_shot(self):
        base = 0.0035
        mult = 0.9
        aiming_time = 2.6
        after_shot = 1.0
        # Lesta layout: di[4] = aimingTime, di[5] = gunShotDispersionFactorsAfterShot.
        lesta_di = [mult, 0.1, 0.18, 0.18, aiming_time, after_shot]
        avatar = _FakeAvatar(
            vehicle_id=7,
            shot_dispersion_angle=base,
            dispersion_info=lesta_di,
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        # In Lesta, updateTargetingInfo still passes aimingTime as argument index 10.
        args = (7, 0.0, 0.0, 1.0, 1.0, mult, after_shot, 0.1, 0.18, 0.18, aiming_time)
        self.module.hook_update_targeting_info(lambda _self, *_args: None, avatar, *args)

        self.assertEqual(self.module.AIMING_RUNTIME['aiming_time'], aiming_time)
        self.assertEqual(self.module.AIMING_RUNTIME['aiming_time_index'], 4)
        self.assertEqual(self.module._caphhh_resolve_aiming_time_seconds(avatar), aiming_time)

        ideal = base * mult
        current = ideal * 2.0
        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [current, ideal, current, ideal],
            0.0,
            0,
        )
        self.assertAlmostEqual(remaining, aiming_time * math.log(2.0), places=6)

    def test_wg_dispersion_info_layout_detects_index_5(self):
        base = 0.0035
        mult = 0.9
        aiming_time = 2.1
        after_shot = 4.0
        # WG 2.4.x layout: di[4] = afterShot, di[5] = aimingTime.
        wg_di = [mult, 0.1, 0.18, 0.18, after_shot, aiming_time]
        avatar = _FakeAvatar(
            vehicle_id=7,
            shot_dispersion_angle=base,
            dispersion_info=wg_di,
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        args = (7, 0.0, 0.0, 1.0, 1.0, mult, 0.1, 0.18, 0.18, after_shot, aiming_time)
        self.module.hook_update_targeting_info(lambda _self, *_args: None, avatar, *args)

        self.assertEqual(self.module.AIMING_RUNTIME['aiming_time'], aiming_time)
        self.assertEqual(self.module.AIMING_RUNTIME['aiming_time_index'], 5)

    def test_update_targeting_info_caches_aiming_time_even_before_gun_descriptor_is_ready(self):
        avatar = _FakeAvatar(
            vehicle_id=7,
            shot_dispersion_angle=None,
            dispersion_info=None,
        )
        self.module.BigWorld = _FakeBigWorld(avatar)

        args = (7, 0.0, 0.0, 1.0, 1.0, 0.85, 0.1, 0.18, 0.18, 4.0, 2.7)
        self.module.hook_update_targeting_info(lambda _self, *_args: None, avatar, *args)

        self.assertEqual(self.module.AIMING_RUNTIME['vehicle_id'], 7)
        self.assertEqual(self.module.AIMING_RUNTIME['aiming_time'], 2.7)
        self.assertEqual(self.module.AIMING_RUNTIME['mult_factor'], 0.85)
        self.assertIsNone(self.module.AIMING_RUNTIME['ideal_dispersion'])

        # Once the vehicle descriptor appears, calculation uses cached mult_factor and aiming_time.
        avatar.vehicleTypeDescriptor = _FakeVehicleDescriptor(0.0036)
        ideal = 0.0036 * 0.85
        remaining = self.module.calculate_aim_time_remaining(
            avatar,
            [ideal * 2.0, ideal, ideal * 2.0, ideal],
            0.0,
            0,
        )
        self.assertAlmostEqual(remaining, 2.7 * math.log(2.0), places=6)

    def test_vehicle_switch_does_not_reuse_previous_vehicle_runtime_cache(self):
        self.module.AIMING_RUNTIME['vehicle_id'] = 7
        self.module.AIMING_RUNTIME['aiming_time'] = 9.9
        self.module.AIMING_RUNTIME['ideal_dispersion'] = 0.01

        new_avatar = _FakeAvatar(
            vehicle_id=42,
            shot_dispersion_angle=0.0030,
            dispersion_info=[0.9, 0.1, 0.15, 0.15, 4.0, 1.8],
        )
        self.module.BigWorld = _FakeBigWorld(new_avatar)

        ideal = 0.0030 * 0.9
        remaining = self.module.calculate_aim_time_remaining(
            new_avatar,
            [ideal * 2.0, ideal, ideal * 2.0, ideal],
            0.0,
            0,
        )
        self.assertAlmostEqual(remaining, 1.8 * math.log(2.0), places=6)


if __name__ == '__main__':
    unittest.main()
