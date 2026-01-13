from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Dict, Optional

from pyrusgeom.vector_2d import Vector2D
from lib.action.go_to_point import GoToPoint
from lib.debug.debug import log
from lib.rcsc.server_param import ServerParam

if TYPE_CHECKING:
    from lib.player.player_agent import PlayerAgent
    from lib.player.world_model import WorldModel
    from lib.player.object_player import PlayerObject
    from lib.player.object_ball import BallObject
    from lib.rcsc.game_mode import GameMode
    from lib.rcsc.server_param import ServerParam


class GoalieActionType(Enum):
    IDLE = "idle"
    GO_TO_POINT = "go_to_point"
    INTERCEPT = "intercept"
    HOLD_BALL = "hold_ball"
    CATCH = "catch"


@dataclass(frozen=True)
class GoalieBehaviorInput:
    world: "WorldModel"
    server_param: "ServerParam"
    game_mode: "GameMode"
    self_player: "PlayerObject"
    ball: "BallObject"
    teammates: list["PlayerObject"]
    opponents: list["PlayerObject"]


@dataclass
class GoalieBehaviorOutput:
    action: GoalieActionType = GoalieActionType.IDLE
    target_point: Optional[Vector2D] = None
    dash_power: float = 0.0
    metadata: Dict[str, object] = field(default_factory=dict)

    def apply(self, agent: "PlayerAgent") -> bool:
        # Output information by mapping the decision to concrete agent actions.
        # This adapter is where behavior outputs become executed commands.
        if self.action is GoalieActionType.GO_TO_POINT and self.target_point is not None:
            log.debug_client().set_target(self.target_point)
            return GoToPoint(self.target_point, 0.2, self.dash_power).execute(agent)

        log.debug_client().add_message(f"goalie_action={self.action.value}")
        return False


class GoalieBehaviorTemplate:
    # Input: a GoalieBehaviorInput snapshot built from the agent world model.
    # Output: a GoalieBehaviorOutput that describes the chosen action and parameters.
    def decide(self, behavior_input: GoalieBehaviorInput) -> GoalieBehaviorOutput:
        return GoalieBehaviorOutput(action=GoalieActionType.IDLE)


def build_goalie_behavior_input(agent: "PlayerAgent") -> GoalieBehaviorInput:
    # Receive information by pulling a consistent snapshot from the agent's world model.
    # This function is the single entry point for building the decision input.
    wm = agent.world()
    return GoalieBehaviorInput(
        world=wm,
        server_param=ServerParam.i(),
        game_mode=wm.game_mode(),
        self_player=wm.self(),
        ball=wm.ball(),
        teammates=[p for p in wm.teammates() if p is not None],
        opponents=[p for p in wm.opponents() if p is not None],
    )
