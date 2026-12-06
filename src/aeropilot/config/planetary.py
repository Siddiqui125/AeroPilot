"""Planetary body configuration models."""

from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class GravityModel(str, Enum):
    INVERSE_SQUARE = "inverse_square"
    CONSTANT = "constant"


class DensityModel(str, Enum):
    EXPONENTIAL = "exponential"
    NONE = "none"
    TABULAR = "tabular"


class WindModel(str, Enum):
    DRYDEN = "dryden"
    NONE = "none"
    CONSTANT = "constant"


class AtmosphereModel(str, Enum):
    EXPONENTIAL = "exponential"
    NONE = "none"


class PlanetProfile(BaseModel):
    """Complete planetary body profile for simulation."""

    name: str = Field(..., description="Display name (Earth, Moon, Mars)")
    gravity: float = Field(..., gt=0, description="Surface gravity [m/s²]")
    gravity_model: GravityModel = Field(default=GravityModel.INVERSE_SQUARE, description="Gravity variation model")
    reference_radius: float = Field(default=6371000.0, gt=0, description="Planetary radius [m]")

    # Atmosphere
    has_atmosphere: bool = Field(default=False, description="Whether body has atmosphere")
    sea_level_density: float = Field(default=0.0, ge=0, description="Sea-level atmospheric density [kg/m³]")
    scale_height: float = Field(default=0.0, ge=0, description="Atmospheric scale height [m]")
    density_model: DensityModel = Field(default=DensityModel.NONE, description="Density vs altitude model")

    # Wind
    wind_model: WindModel = Field(default=WindModel.NONE, description="Wind/turbulence model")

    # Surface properties
    surface_friction: float = Field(default=0.5, ge=0, le=1, description="Coulomb friction coefficient")
    surface_bearing_capacity_kpa: float = Field(default=100.0, gt=0, description="Surface bearing capacity [kPa]")
    max_slope_deg: float = Field(default=5.0, ge=0, le=45, description="Maximum surface slope [deg]")

    @field_validator("sea_level_density")
    @classmethod
    def check_atmosphere_consistency(cls, v, info):
        if info.data.get("has_atmosphere") and v <= 0:
            raise ValueError("sea_level_density must be > 0 when has_atmosphere=true")
        if not info.data.get("has_atmosphere") and v != 0:
            raise ValueError("sea_level_density must be 0 when has_atmosphere=false")
        return v

    @field_validator("scale_height")
    @classmethod
    def check_scale_height(cls, v, info):
        if info.data.get("has_atmosphere") and v <= 0:
            raise ValueError("scale_height must be > 0 when has_atmosphere=true")
        return v

    def gravity_at_altitude(self, altitude: float) -> float:
        """Compute gravity at given altitude [m/s²]."""
        if self.gravity_model == GravityModel.INVERSE_SQUARE:
            r = self.reference_radius + altitude
            return self.gravity * (self.reference_radius / r) ** 2
        return self.gravity

    def density_at_altitude(self, altitude: float) -> float:
        """Compute atmospheric density at altitude [kg/m³]."""
        if not self.has_atmosphere or self.density_model == DensityModel.NONE:
            return 0.0
        if self.density_model == DensityModel.EXPONENTIAL:
            if self.scale_height <= 0:
                return 0.0
            return self.sea_level_density * pow(2.718281828, -altitude / self.scale_height)
        return 0.0

    model_config = {"extra": "forbid"}