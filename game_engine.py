import json
import logging
import math
import time
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class Upgrade:
    key: str
    name: str
    description: str
    base_cost: int
    cost_multiplier: float
    level: int = 0

    @property
    def current_cost(self) -> int:
        return int(self.base_cost * (self.cost_multiplier ** self.level))

@dataclass
class GameState:
    earned_clicks: float = 0.0
    total_lifetime_clicks: float = 0.0
    real_clicks_fired: int = 0
    upgrades: dict[str, Upgrade] = field(default_factory=dict)


    def trigger_six_seven_tax(self) -> int:
        # yea idk read the code
        lost = max(0, int(self.earned_clicks * 0.80))
        self.earned_clicks -= lost
        return lost

    def apply_clanker_debt(self, penalty: int = 1_000_000) -> int:
        # im sorry bro like im just laughing so hard rn 
        # subtracts 1 mil clicks from the user, yes debt is included for funzies
        self.earned_clicks -= penalty
        return penalty
    
    def __post_init__(self):
        if not self.upgrades:
            self.upgrades = {
                "finger_gym": Upgrade(
                    key="finger_gym",
                    name="Finger gym Membership",
                    description="+1 Earned Click per manual button press",
                    base_cost=15,
                    cost_multiplier=1.45,
                ),
                "hamster_wheel": Upgrade(
                    key="hamster_wheel",
                    name="Caffeinated Hamster",
                    description="+2 Passive Earned Clicks/sec (feeds your ammo)",
                    base_cost=50,
                    cost_multiplier=1.50,
                ),
                "click_farm": Upgrade(
                    key="click_farm",
                    name="Basement Click Farm",
                    description="+12 Passive Earned Clicks/sec",
                    base_cost=300,
                    cost_multiplier=1.55,
                ),
                "overclock_motor": Upgrade(
                    key="overclock_motor",
                    name="Servo Overclocking",
                    description="+3 Real OS Clicks/sec max speed",
                    base_cost=100,
                    cost_multiplier=1.60,
                ),
                "quantum_macro": Upgrade(
                    key="quantum_macro",
                    name="Quantum Click Reactor",
                    description="+75 Passive Earned Clicks/sec",
                    base_cost=2000,
                    cost_multiplier=1.65,
                ),
            }

    @property
    def manual_click_power(self) -> int:
        return 1 + self.upgrades["finger_gym"].level

    @property
    def passive_cps(self) -> float:
        return (
            self.upgrades["hamster_wheel"].level * 2.0
            + self.upgrades["click_farm"].level * 12.0
            + self.upgrades["quantum_macro"].level * 75.0
        )

    @property
    def real_autoclicker_cps(self) -> int:
        #very very very very very very very very very very very very very very slow click
        return 1 + (self.upgrades["overclock_motor"].level * 3)

    def manual_click(self):
        gain = self.manual_click_power
        self.earned_clicks += gain
        self.total_lifetime_clicks += gain

    def tick_passive(self, dt: float):
        if self.passive_cps > 0:
            gain = self.passive_cps * dt
            self.earned_clicks += gain
            self.total_lifetime_clicks += gain

    def try_buy_upgrade(self, key: str) -> bool:
        upg = self.upgrades.get(key)
        if not upg:
            return False
        cost = upg.current_cost
        if self.earned_clicks >= cost:
            self.earned_clicks -= cost
            upg.level += 1
            return True
        return False

    def try_consume_real_click(self) -> bool:
        if self.earned_clicks >= 1.0:
            self.earned_clicks -= 1.0
            self.real_clicks_fired += 1
            return True
        return False

class SaveManager:
    save_file = Path("annoying_autoclicker_save.json")

    @classmethod
    def save(cls, state: GameState):
        data = {
            "earned_clicks": state.earned_clicks,
            "total_lifetime_clicks": state.total_lifetime_clicks,
            "real_clicks_fired": state.real_clicks_fired,
            "levels": {k: u.level for k, u in state.upgrades.items()},
            "saved_at": time.time()
        }
        cls.save_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    @classmethod
    def load(cls) -> GameState:
        state = GameState()
        if not cls.save_file.exists():
            return state
        try:
            data = json.loads(cls.save_file.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("save contents must be a JSON object")
            earned_clicks = float(data.get("earned_clicks", 0.0))
            total_lifetime_clicks = float(
                data.get("total_lifetime_clicks", data.get("total_life_clicks", 0.0))
            )
            raw_real_clicks_fired = data.get("real_clicks_fired", 0)
            if isinstance(raw_real_clicks_fired, bool) or (
                isinstance(raw_real_clicks_fired, float)
                and not raw_real_clicks_fired.is_integer()
            ):
                raise ValueError("fired clicks must be an integer")
            real_clicks_fired = int(raw_real_clicks_fired)
            levels = data.get("levels", {})
            if not math.isfinite(earned_clicks) or not math.isfinite(total_lifetime_clicks):
                raise ValueError("click totals must be finite numbers")
            if total_lifetime_clicks < 0 or real_clicks_fired < 0:
                raise ValueError("lifetime clicks and fired clicks cannot be negative")
            if not isinstance(levels, dict):
                raise ValueError("upgrade levels must be a JSON object")

            parsed_levels = {}
            for key, lvl in levels.items():
                if key in state.upgrades:
                    if isinstance(lvl, bool) or (
                        isinstance(lvl, float) and not lvl.is_integer()
                    ):
                        raise ValueError(f"upgrade level for {key!r} must be an integer")
                    level = int(lvl)
                    if level < 0:
                        raise ValueError(f"upgrade level for {key!r} cannot be negative")
                    upgrade = state.upgrades[key]
                    int(upgrade.base_cost * (upgrade.cost_multiplier ** level))
                    parsed_levels[key] = level
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError, OverflowError) as exc:
            logging.warning("Could not load save file %s; using defaults: %s", cls.save_file, exc)
            return state

        state.earned_clicks = earned_clicks
        state.total_lifetime_clicks = total_lifetime_clicks
        state.real_clicks_fired = real_clicks_fired
        for key, level in parsed_levels.items():
            state.upgrades[key].level = level
        return state