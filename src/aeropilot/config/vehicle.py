"""Vehicle configuration models."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator
import numpy as np


class VehicleType(str, Enum):
    ROCKET_VTV = "rocket_vtv"
    LANDER = "lander"


class EngineConfig(BaseModel):
    """Single engine configuration."""

    position_m: List[float] = Field(..., min_length=3, max_length=3, description="Position relative to CG [m] in body frame")
    max_thrust_N: float = Field(..., gt=0, description="Maximum thrust [N]")
    min_thrust_N: float = Field(..., ge=0, description="Minimum thrust [N]")
    isp_s: float = Field(..., gt=0, description="Specific impulse [s]")
    gimbal_limit_deg: float = Field(default=0.0, ge=0, le=90, description="Gimbal limit [deg]")
    gimbal_rate_limit_deg_s: float = Field(default=0.0, ge=0, description="Gimbal rate limit [deg/s]")

    @field_validator("min_thrust_N")
    @classmethod
    def check_min_thrust(cls, v, info):
        if v > info.data.get("max_thrust_N", float("inf")):
            raise ValueError("min_thrust_N cannot exceed max_thrust_N")
        return v


class LegConfig(BaseModel):
    """Landing leg configuration."""

    count: int = Field(default=4, ge=3, le=8, description="Number of legs")
    stroke_m: float = Field(..., gt=0, description="Maximum leg stroke [m]")
    spring_k_Nm: float = Field(..., gt=0, description="Spring constant [N/m]")
    damper_c_Nsm: float = Field(..., gt=0, description="Damper coefficient [Ns/m]")
    footpad_radius_m: float = Field(..., gt=0, description="Footpad radius [m]")


class RCSConfig(BaseModel):
    """RCS thruster configuration."""

    thruster_count: int = Field(default=0, ge=0, description="Number of RCS thrusters")
    thrust_N: float = Field(default=0.0, ge=0, description="Per-thruster thrust [N]")
    positions_m: List[List[float]] = Field(default_factory=list, description="Thruster positions relative to CG [m]")


class VehicleConfig(BaseModel):
    """Complete vehicle configuration for simulation."""

    vehicle_type: VehicleType = Field(..., description="Vehicle type determines action space")
    dry_mass_kg: float = Field(..., gt=0, description="Dry mass [kg]")
    propellant_mass_kg: float = Field(..., ge=0, description="Initial propellant mass [kg]")
    cg_location_m: List[float] = Field(..., min_length=3, max_length=3, description="CG location in body frame [m]")
    inertia_tensor_kgm2: List[List[float]] = Field(..., description="3x3 inertia tensor [kg·m²]")

    # Main engine(s)
    engines: List[EngineConfig] = Field(..., min_length=1, description="Main engine configurations")

    # Landing gear
    legs: LegConfig = Field(..., description="Landing leg configuration")

    # Aerodynamics
    cross_section_m2: float = Field(..., gt=0, description="Reference cross-sectional area [m²]")
    drag_coeff: float = Field(default=0.5, ge=0, description="Drag coefficient")

    # RCS (for lander type)
    rcs: Optional[RCSConfig] = Field(default=None, description="RCS configuration")

    @field_validator("inertia_tensor_kgm2")
    @classmethod
    def check_inertia_tensor(cls, v):
        if len(v) != 3 or any(len(row) != 3 for row in v):
            raise ValueError("inertia_tensor_kgm2 must be 3x3")
        # Check symmetry (approximately)
        for i in range(3):
            for j in range(3):
                if abs(v[i][j] - v[j][i]) > 1e-6:
                    raise ValueError("inertia_tensor_kgm2 must be symmetric")
        return v

    @field_validator("engines")
    @classmethod
    def check_engine_count(cls, v, info):
        vtype = info.data.get("vehicle_type")
        if vtype == VehicleType.ROCKET_VTV and len(v) != 1:
            raise ValueError("rocket_vtv must have exactly 1 engine")
        return v

    @field_validator("rcs")
    @classmethod
    def check_rcs_for_lander(cls, v):
        # This only runs if rcs is provided in input
        return v

    @model_validator(mode="after")
    def validate_rcs_for_vehicle_type(self):
        if self.vehicle_type == VehicleType.LANDER and self.rcs is None:
            raise ValueError("lander must have RCS configuration")
        if self.vehicle_type == VehicleType.ROCKET_VTV and self.rcs is not None:
            raise ValueError("rocket_vtv should not have RCS (uses TVC)")
        return self

    @property
    def total_max_thrust_N(self) -> float:
        return sum(e.max_thrust_N for e in self.engines)

    @property
    def total_min_thrust_N(self) -> float:
        return sum(e.min_thrust_N for e in self.engines)

    @property
    def initial_total_mass_kg(self) -> float:
        return self.dry_mass_kg + self.propellant_mass_kg

    def inertia_tensor_np(self) -> np.ndarray:
        return np.array(self.inertia_tensor_kgm2, dtype=np.float64)

    def cg_location_np(self) -> np.ndarray:
        return np.array(self.cg_location_m, dtype=np.float64)

    model_config = {"extra": "forbid"}
