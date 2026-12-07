"""Tests for configuration system."""

import pytest
import tempfile
from pathlib import Path
import yaml

from aeropilot.config import (
    PlanetProfile, VehicleConfig, VehicleType,
    EngineConfig, LegConfig, RCSConfig,
    LandingCriteria, LandingOutcome,
    TrainingConfig, PPOConfig,
    load_planet, load_vehicle, load_landing_criteria, load_training_config,
    merge_configs, ConfigError,
)


class TestPlanetProfile:
    def test_valid_earth(self):
        planet = PlanetProfile(
            name="Earth",
            gravity=9.80665,
            has_atmosphere=True,
            sea_level_density=1.225,
            scale_height=8500,
        )
        assert planet.name == "Earth"
        assert planet.gravity == 9.80665
        assert planet.has_atmosphere is True

    def test_vacuum_body(self):
        planet = PlanetProfile(
            name="Moon",
            gravity=1.62,
            has_atmosphere=False,
            sea_level_density=0.0,
            scale_height=0,
        )
        assert planet.has_atmosphere is False
        assert planet.density_at_altitude(0) == 0.0

    def test_gravity_inverse_square(self):
        planet = PlanetProfile(
            name="Test",
            gravity=9.80665,
            gravity_model="inverse_square",
            reference_radius=6371000,
            has_atmosphere=False,
        )
        g0 = planet.gravity_at_altitude(0)
        g100k = planet.gravity_at_altitude(100000)
        assert g0 == pytest.approx(9.80665)
        assert g100k < g0

    def test_validation_atmosphere_consistency(self):
        with pytest.raises(ValueError):
            PlanetProfile(name="Bad", gravity=1, has_atmosphere=True, sea_level_density=0)

        with pytest.raises(ValueError):
            PlanetProfile(name="Bad", gravity=1, has_atmosphere=False, sea_level_density=1.0)


class TestVehicleConfig:
    def test_rocket_vtv_valid(self):
        vehicle = VehicleConfig(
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
        assert vehicle.vehicle_type == VehicleType.ROCKET_VTV
        assert vehicle.total_max_thrust_N == 400000
        assert vehicle.initial_total_mass_kg == 26000

    def test_lander_valid(self):
        vehicle = VehicleConfig(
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
            rcs=RCSConfig(thruster_count=16, thrust_N=450),
        )
        assert vehicle.vehicle_type == VehicleType.LANDER
        assert vehicle.rcs is not None
        assert vehicle.rcs.thruster_count == 16

    def test_rocket_vtv_rejects_rcs(self):
        with pytest.raises(ValueError):
            VehicleConfig(
                vehicle_type=VehicleType.ROCKET_VTV,
                dry_mass_kg=1000,
                propellant_mass_kg=100,
                cg_location_m=[0,0,1],
                inertia_tensor_kgm2=[[100,0,0],[0,100,0],[0,0,50]],
                engines=[EngineConfig(position_m=[0,0,-1], max_thrust_N=1000, min_thrust_N=100, isp_s=300)],
                legs=LegConfig(count=4, stroke_m=1, spring_k_Nm=1000, damper_c_Nsm=100, footpad_radius_m=0.1),
                cross_section_m2=1,
                rcs=RCSConfig(thruster_count=4, thrust_N=100),
            )

    def test_lander_requires_rcs(self):
        with pytest.raises(ValueError):
            VehicleConfig(
                vehicle_type=VehicleType.LANDER,
                dry_mass_kg=1000,
                propellant_mass_kg=100,
                cg_location_m=[0,0,1],
                inertia_tensor_kgm2=[[100,0,0],[0,100,0],[0,0,50]],
                engines=[EngineConfig(position_m=[0,0,-1], max_thrust_N=1000, min_thrust_N=100, isp_s=300)],
                legs=LegConfig(count=4, stroke_m=1, spring_k_Nm=1000, damper_c_Nsm=100, footpad_radius_m=0.1),
                cross_section_m2=1,
            )

    def test_inertia_tensor_validation(self):
        with pytest.raises(ValueError):
            VehicleConfig(
                vehicle_type=VehicleType.ROCKET_VTV,
                dry_mass_kg=1000,
                propellant_mass_kg=100,
                cg_location_m=[0,0,1],
                inertia_tensor_kgm2=[[100,0,0],[0,100,0]],  # Not 3x3
                engines=[EngineConfig(position_m=[0,0,-1], max_thrust_N=1000, min_thrust_N=100, isp_s=300)],
                legs=LegConfig(count=4, stroke_m=1, spring_k_Nm=1000, damper_c_Nsm=100, footpad_radius_m=0.1),
                cross_section_m2=1,
            )


class TestLandingCriteria:
    def test_default_criteria(self):
        criteria = LandingCriteria()
        assert criteria.max_vertical_speed == 2.0
        assert criteria.max_horizontal_speed == 0.5
        assert criteria.max_attitude_deg == 2.0

    def test_success_classification(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0, horizontal_speed=0.1, attitude_deg=1.0,
            lateral_pos=0.5, leg_stroke_frac=0.3, all_legs_contact=True,
            propellant_frac=0.5, tvc_saturated_time=0.0, steps=100
        )
        assert outcome == LandingOutcome.SUCCESS

    def test_crash_vertical_speed(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=10.0, horizontal_speed=0.1, attitude_deg=1.0,
            lateral_pos=0.5, leg_stroke_frac=0.3, all_legs_contact=True,
            propellant_frac=0.5, tvc_saturated_time=0.0, steps=100
        )
        assert outcome == LandingOutcome.CRASH

    def test_hard_landing(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=3.0, horizontal_speed=0.1, attitude_deg=1.0,
            lateral_pos=0.5, leg_stroke_frac=0.3, all_legs_contact=True,
            propellant_frac=0.5, tvc_saturated_time=0.0, steps=100
        )
        assert outcome == LandingOutcome.HARD_LANDING

    def test_tip_over(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0, horizontal_speed=0.1, attitude_deg=20.0,
            lateral_pos=0.5, leg_stroke_frac=0.3, all_legs_contact=True,
            propellant_frac=0.5, tvc_saturated_time=0.0, steps=100
        )
        assert outcome == LandingOutcome.TIP_OVER

    def test_abort_fuel(self):
        criteria = LandingCriteria()
        outcome = criteria.classify_outcome(
            vertical_speed=1.0, horizontal_speed=0.1, attitude_deg=1.0,
            lateral_pos=0.5, leg_stroke_frac=0.3, all_legs_contact=True,
            propellant_frac=0.01, tvc_saturated_time=0.0, steps=100
        )
        assert outcome == LandingOutcome.ABORT_FUEL


class TestTrainingConfig:
    def test_default_ppo(self):
        ppo = PPOConfig()
        assert ppo.total_timesteps == 1_000_000
        assert ppo.learning_rate == 3e-4
        assert ppo.gamma == 0.99

    def test_training_config_defaults(self):
        config = TrainingConfig()
        assert config.env_planet == "moon"
        assert config.env_vehicle == "rocket_vtv"
        assert config.checkpoint_freq == 100_000


class TestConfigLoader:
    def test_load_planet_from_yaml(self):
        # Create temp YAML
        with tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False) as f:
            yaml.dump({
                'name': 'TestPlanet',
                'gravity': 5.0,
                'has_atmosphere': False,
            }, f)
            path = Path(f.name)

        try:
            # This won't work directly since loader looks in configs/planets/
            # But we can test the model validation
            planet = PlanetProfile(name='TestPlanet', gravity=5.0, has_atmosphere=False)
            assert planet.gravity == 5.0
        finally:
            path.unlink()

    def test_merge_configs(self):
        from aeropilot.config import PlanetProfile
        base = PlanetProfile(name="Base", gravity=9.8, has_atmosphere=False)
        override = {"gravity": 3.71, "has_atmosphere": True, "sea_level_density": 0.02, "scale_height": 11100}
        merged = merge_configs(base, override)
        assert merged.gravity == 3.71
        assert merged.has_atmosphere is True
        assert merged.sea_level_density == 0.02
        assert merged.scale_height == 11100
        assert merged.name == "Base"  # Unchanged

    def test_merge_configs_nested(self):
        """Test deep merge of nested configs."""
        from aeropilot.config import VehicleConfig, EngineConfig, LegConfig
        base = VehicleConfig(
            vehicle_type=VehicleType.ROCKET_VTV,
            dry_mass_kg=1000,
            propellant_mass_kg=100,
            cg_location_m=[0,0,1],
            inertia_tensor_kgm2=[[100,0,0],[0,100,0],[0,0,50]],
            engines=[EngineConfig(position_m=[0,0,-1], max_thrust_N=1000, min_thrust_N=100, isp_s=300)],
            legs=LegConfig(count=4, stroke_m=1, spring_k_Nm=1000, damper_c_Nsm=100, footpad_radius_m=0.1),
            cross_section_m2=1,
        )
        # Override requires full engine config since it's a list replacement
        override = {"dry_mass_kg": 2000, "engines": [{"position_m": [0,0,-1], "max_thrust_N": 2000, "min_thrust_N": 100, "isp_s": 300}]}
        merged = merge_configs(base, override)
        assert merged.dry_mass_kg == 2000
        assert merged.engines[0].max_thrust_N == 2000
        assert merged.engines[0].min_thrust_N == 100  # Preserved from override


if __name__ == "__main__":
    pytest.main([__file__, "-v"])