"""Tests for AeroPilot environment."""

import pytest
import numpy as np
import gymnasium as gym

from aeropilot.env import AeroPilotEnv, make_observation_space, make_action_space
from aeropilot.config import VehicleType, VehicleConfig, PlanetProfile, LandingCriteria


class TestObservationSpace:
    """Test observation space matches requirements §4.2."""

    def test_observation_space_shape(self):
        obs_space = make_observation_space()
        assert obs_space.shape == (21,)
        assert obs_space.dtype == np.float32

    def test_observation_space_bounds(self):
        obs_space = make_observation_space()
        # Check key bounds
        assert obs_space.low[0] == -1000.0   # pos_x
        assert obs_space.high[0] == 1000.0
        assert obs_space.low[1] == 0.0       # pos_z (altitude >= 0)
        assert obs_space.low[6] == 0.0       # propellant_frac
        assert obs_space.high[6] == 1.0
        assert obs_space.low[7] == 0.0       # leg_contact_left (0/1)
        assert obs_space.high[7] == 1.0


class TestActionSpace:
    """Test action spaces match requirements §4.3."""

    def test_rocket_action_space(self):
        """Rocket VTV: 2D continuous [throttle, gimbal]."""
        # Create minimal rocket config
        from aeropilot.config import VehicleConfig, EngineConfig, LegConfig
        rocket_config = VehicleConfig(
            vehicle_type=VehicleType.ROCKET_VTV,
            dry_mass_kg=22000,
            propellant_mass_kg=4000,
            cg_location_m=[0, 0, 2.8],
            inertia_tensor_kgm2=[[12000,0,0],[0,12000,0],[0,0,8000]],
            engines=[EngineConfig(
                position_m=[0,0,-3.0],
                max_thrust_N=400000,
                min_thrust_N=40000,
                isp_s=350,
                gimbal_limit_deg=12,
            )],
            legs=LegConfig(count=4, stroke_m=1.5, spring_k_Nm=500000, damper_c_Nsm=50000, footpad_radius_m=0.3),
            cross_section_m2=10.2,
            drag_coeff=0.5,
        )
        action_space = make_action_space(rocket_config)
        assert action_space.shape == (2,)
        assert action_space.low[0] == pytest.approx(40000/400000, rel=1e-3)  # min throttle
        assert action_space.high[0] == 1.0
        assert action_space.low[1] == pytest.approx(-np.deg2rad(12), rel=1e-3)
        assert action_space.high[1] == pytest.approx(np.deg2rad(12), rel=1e-3)

    def test_lander_action_space(self):
        """Lander: 3D continuous [main, rcs_pitch, rcs_yaw]."""
        from aeropilot.config import VehicleConfig, EngineConfig, LegConfig, RCSConfig
        lander_config = VehicleConfig(
            vehicle_type=VehicleType.LANDER,
            dry_mass_kg=4500,
            propellant_mass_kg=8200,
            cg_location_m=[0, 0, 1.2],
            inertia_tensor_kgm2=[[2500,0,0],[0,2500,0],[0,0,1800]],
            engines=[EngineConfig(
                position_m=[0,0,-1.5],
                max_thrust_N=45000,
                min_thrust_N=4500,
                isp_s=311,
            )],
            legs=LegConfig(count=4, stroke_m=0.9, spring_k_Nm=200000, damper_c_Nsm=20000, footpad_radius_m=0.4),
            cross_section_m2=4.5,
            drag_coeff=1.2,
            rcs=RCSConfig(thruster_count=16, thrust_N=450, positions_m=[]),
        )
        action_space = make_action_space(lander_config)
        assert action_space.shape == (3,)
        assert action_space.low[0] == 0.1
        assert action_space.high[0] == 1.0
        assert action_space.low[1] == -1.0
        assert action_space.high[1] == 1.0
        assert action_space.low[2] == -1.0
        assert action_space.high[2] == 1.0


class TestAeroPilotEnv:
    """Test Gymnasium environment contract."""

    @pytest.fixture
    def env(self):
        env = AeroPilotEnv(planet="moon", vehicle="rocket_vtv", render_mode=None)
        yield env
        env.close()

    def test_reset_returns_obs_and_info(self, env):
        obs, info = env.reset(seed=42)
        assert obs.shape == (21,)
        assert obs.dtype == np.float32
        assert isinstance(info, dict)
        assert "planet" in info
        assert "vehicle" in info

    def test_reset_deterministic_with_seed(self, env):
        obs1, _ = env.reset(seed=123)
        obs2, _ = env.reset(seed=123)
        np.testing.assert_array_equal(obs1, obs2)

    def test_step_returns_correct_tuple(self, env):
        env.reset(seed=42)
        action = env.action_space.sample()
        obs, reward, terminated, truncated, info = env.step(action)

        assert obs.shape == (21,)
        assert isinstance(reward, (float, np.floating))
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)

    def test_step_action_clipping(self, env):
        env.reset(seed=42)
        # Action outside bounds should be clipped
        action = np.array([2.0, 2.0], dtype=np.float32)
        obs, reward, terminated, truncated, info = env.step(action)
        # Should not raise, action clipped internally

    def test_episode_terminates_on_landing(self, env):
        """Test that episode terminates when landing occurs."""
        env.reset(seed=42)
        # Run many steps with zero thrust (free fall)
        for _ in range(2000):
            action = np.array([0.1, 0.0], dtype=np.float32)  # Min throttle
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                break
        # Should terminate or truncate eventually
        assert terminated or truncated

    def test_observation_contains_valid_values(self, env):
        env.reset(seed=42)
        obs, _, _, _, _ = env.step(env.action_space.sample())
        # No NaN or Inf
        assert np.all(np.isfinite(obs))
        # Propellant fraction in [0, 1]
        assert 0 <= obs[6] <= 1
        # Leg contacts are 0 or 1
        assert obs[7] in [0, 1]
        assert obs[8] in [0, 1]
        # Phase in [0, 4]
        assert 0 <= obs[20] <= 4

    def test_render_modes(self):
        env = AeroPilotEnv(planet="moon", vehicle="rocket_vtv", render_mode="rgb_array")
        env.reset(seed=42)
        frame = env.render()
        assert frame is not None
        assert frame.shape == (600, 800, 3)  # H, W, C
        assert frame.dtype == np.uint8
        env.close()

    def test_env_config_hash(self, env):
        hash1 = env.get_config_hash()
        hash2 = env.get_config_hash()
        assert hash1 == hash2
        assert len(hash1) == 12


class TestPhysicsEngine:
    """Test physics engine components."""

    def test_gravity_inverse_square(self):
        from aeropilot.config import PlanetProfile, GravityModel
        planet = PlanetProfile(
            name="Test",
            gravity=9.80665,
            gravity_model=GravityModel.INVERSE_SQUARE,
            reference_radius=6371000,
            has_atmosphere=False,
        )
        # At surface
        g0 = planet.gravity_at_altitude(0)
        assert g0 == pytest.approx(9.80665, rel=1e-6)
        # At 100km
        g100k = planet.gravity_at_altitude(100000)
        assert g100k < g0
        assert g100k == pytest.approx(9.80665 * (6371000/6471000)**2, rel=1e-6)

    def test_density_exponential(self):
        from aeropilot.config import PlanetProfile, DensityModel
        planet = PlanetProfile(
            name="Test",
            gravity=9.80665,
            has_atmosphere=True,
            sea_level_density=1.225,
            scale_height=8500,
            density_model=DensityModel.EXPONENTIAL,
        )
        rho0 = planet.density_at_altitude(0)
        assert rho0 == pytest.approx(1.225, rel=1e-6)
        # At scale height
        rho_H = planet.density_at_altitude(8500)
        assert rho_H == pytest.approx(1.225 * np.exp(-1), rel=1e-3)


class TestLandingCriteria:
    """Test landing criteria classification."""

    def test_success_classification(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0,
            horizontal_speed=0.1,
            attitude_deg=1.0,
            lateral_pos=0.5,
            leg_stroke_frac=0.3,
            all_legs_contact=True,
            propellant_frac=0.5,
            tvc_saturated_time=0.0,
            steps=100,
        )
        assert outcome == "SUCCESS"

    def test_crash_classification(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=10.0,  # > hard threshold
            horizontal_speed=0.1,
            attitude_deg=1.0,
            lateral_pos=0.5,
            leg_stroke_frac=0.3,
            all_legs_contact=True,
            propellant_frac=0.5,
            tvc_saturated_time=0.0,
            steps=100,
        )
        assert outcome == "CRASH"

    def test_hard_landing_classification(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=3.0,  # Between success and crash
            horizontal_speed=0.1,
            attitude_deg=1.0,
            lateral_pos=0.5,
            leg_stroke_frac=0.3,
            all_legs_contact=True,
            propellant_frac=0.5,
            tvc_saturated_time=0.0,
            steps=100,
        )
        assert outcome == "HARD_LANDING"

    def test_tip_over_classification(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0,
            horizontal_speed=0.1,
            attitude_deg=20.0,  # > tip_over_angle
            lateral_pos=0.5,
            leg_stroke_frac=0.3,
            all_legs_contact=True,
            propellant_frac=0.5,
            tvc_saturated_time=0.0,
            steps=100,
        )
        assert outcome == "TIP_OVER"

    def test_abort_fuel(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0,
            horizontal_speed=0.1,
            attitude_deg=1.0,
            lateral_pos=0.5,
            leg_stroke_frac=0.3,
            all_legs_contact=True,
            propellant_frac=0.01,  # < min_fuel_fraction
            tvc_saturated_time=0.0,
            steps=100,
        )
        assert outcome == "ABORT_FUEL"


class TestRewardFunction:
    """Test reward function."""

    def test_terminal_rewards(self):
        from aeropilot.env.reward import compute_reward, TERMINAL_REWARDS
        from aeropilot.config import LandingOutcome

        # Mock state/next_state
        state = np.zeros(21, dtype=np.float32)
        next_state = np.zeros(21, dtype=np.float32)
        action = np.array([0.5, 0.0], dtype=np.float32)

        for outcome, expected_reward in TERMINAL_REWARDS.items():
            reward = compute_reward(
                state, action, next_state,
                terminated=True, truncated=False,
                info={"outcome": outcome.value},
            )
            assert reward == expected_reward, f"{outcome.value}: got {reward}, expected {expected_reward}"

    def test_dense_reward_bounded(self):
        from aeropilot.env.reward import compute_reward

        state = np.zeros(21, dtype=np.float32)
        next_state = np.zeros(21, dtype=np.float32)
        action = np.array([0.5, 0.0], dtype=np.float32)

        reward = compute_reward(
            state, action, next_state,
            terminated=False, truncated=False,
            info={},
        )
        # Dense reward should be reasonable (not huge)
        assert -1000 < reward < 1000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])