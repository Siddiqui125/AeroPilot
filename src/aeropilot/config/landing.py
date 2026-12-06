"""Landing criteria and outcome classification."""

from enum import Enum
from pydantic import BaseModel, Field, field_validator


class LandingOutcome(str, Enum):
    """Episode outcome classification."""

    SUCCESS = "SUCCESS"
    HARD_LANDING = "HARD_LANDING"
    CRASH = "CRASH"
    TIP_OVER = "TIP_OVER"
    ABORT_FUEL = "ABORT_FUEL"
    ABORT_CONTROL = "ABORT_CONTROL"
    ABORT_SENSOR = "ABORT_SENSOR"
    TIMEOUT = "TIMEOUT"


class LandingCriteria(BaseModel):
    """Configurable thresholds for landing success evaluation."""

    max_vertical_speed: float = Field(default=2.0, gt=0, description="Max vertical speed at contact [m/s]")
    max_horizontal_speed: float = Field(default=0.5, gt=0, description="Max horizontal speed at contact [m/s]")
    max_attitude_deg: float = Field(default=2.0, gt=0, le=90, description="Max attitude deviation at contact [deg]")
    landing_zone_radius: float = Field(default=2.0, gt=0, description="Landing zone radius from pad center [m]")
    max_leg_stroke_frac: float = Field(default=0.8, gt=0, le=1.0, description="Max leg stroke as fraction of max")
    require_all_legs: bool = Field(default=True, description="Require all legs to contact")
    tip_over_angle_deg: float = Field(default=15.0, gt=0, le=90, description="Tip-over detection angle [deg]")
    min_fuel_fraction: float = Field(default=0.02, ge=0, lt=1, description="Minimum propellant fraction before abort")
    max_episode_steps: int = Field(default=1000, gt=0, description="Maximum steps per episode")

    # Hard landing thresholds (between success and crash)
    hard_vertical_speed: float = Field(default=5.0, gt=0, description="Vertical speed threshold for hard landing [m/s]")
    hard_attitude_deg: float = Field(default=5.0, gt=0, le=90, description="Attitude threshold for hard landing [deg]")

    @field_validator("hard_vertical_speed")
    @classmethod
    def check_hard_vertical(cls, v, info):
        if v <= info.data.get("max_vertical_speed", 0):
            raise ValueError("hard_vertical_speed must be > max_vertical_speed")
        return v

    @field_validator("hard_attitude_deg")
    @classmethod
    def check_hard_attitude(cls, v, info):
        if v <= info.data.get("max_attitude_deg", 0):
            raise ValueError("hard_attitude_deg must be > max_attitude_deg")
        return v

    @field_validator("tip_over_angle_deg")
    @classmethod
    def check_tip_over(cls, v, info):
        if v <= info.data.get("max_attitude_deg", 0):
            raise ValueError("tip_over_angle_deg must be > max_attitude_deg")
        return v

    def classify_outcome(
        self,
        vertical_speed: float,
        horizontal_speed: float,
        attitude_deg: float,
        lateral_pos: float,
        leg_stroke_frac: float,
        all_legs_contact: bool,
        propellant_frac: float,
        tvc_saturated_time: float,
        steps: int,
    ) -> LandingOutcome:
        """Classify landing outcome based on final state."""

        # Check abort conditions first
        if propellant_frac < self.min_fuel_fraction:
            return LandingOutcome.ABORT_FUEL

        if tvc_saturated_time > 3.0:
            return LandingOutcome.ABORT_CONTROL

        if steps >= self.max_episode_steps:
            return LandingOutcome.TIMEOUT

        # Check tip-over (most severe)
        if attitude_deg > self.tip_over_angle_deg:
            return LandingOutcome.TIP_OVER

        # Check crash conditions
        if vertical_speed > self.hard_vertical_speed:
            return LandingOutcome.CRASH
        if attitude_deg > self.hard_attitude_deg:
            return LandingOutcome.CRASH

        # Check success criteria
        vertical_ok = abs(vertical_speed) < self.max_vertical_speed
        horizontal_ok = abs(horizontal_speed) < self.max_horizontal_speed
        attitude_ok = attitude_deg < self.max_attitude_deg
        position_ok = abs(lateral_pos) < self.landing_zone_radius
        stroke_ok = leg_stroke_frac < self.max_leg_stroke_frac
        legs_ok = (not self.require_all_legs) or all_legs_contact

        if all([vertical_ok, horizontal_ok, attitude_ok, position_ok, stroke_ok, legs_ok]):
            return LandingOutcome.SUCCESS

        # Hard landing (between success and crash)
        return LandingOutcome.HARD_LANDING

    model_config = {"extra": "forbid"}