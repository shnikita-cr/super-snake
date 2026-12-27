"""Tests for the game engine: the shared rules behind both editions."""
from snake import engine_data
from snake.engine_core import Engine


def test_reset_sets_three_segment_snake():
    engine = Engine({}, best=0)
    assert len(engine.snake) == 3
    assert engine.score == 0
    assert engine.dead is False
    assert engine.paused is False


def test_moves_right_and_keeps_length():
    engine = Engine({}, best=0)
    head = engine.snake[0]
    engine.tick()
    assert engine.snake[0] == (head[0] + 1, head[1])
    assert len(engine.snake) == 3


def test_rejects_reversal_but_accepts_turn():
    engine = Engine({}, best=0)
    engine.steer((0, -1))  # Up is a turn from Right, accepted
    assert engine.pending == (0, -1)
    engine.tick()  # direction becomes (0, -1)
    engine.steer((0, 1))  # Down is a reversal of Up, rejected
    assert engine.pending == (0, -1)


def test_wraps_through_edge():
    engine = Engine({}, best=0)
    engine.cols, engine.rows = 30, 20
    engine.snake = [(engine.cols - 1, 5), (engine.cols - 2, 5),
                    (engine.cols - 3, 5)]
    engine.food = (1, 1)
    engine.tick()
    assert engine.snake[0] == (0, 5)
    assert len(engine.snake) == 3


def test_eating_food_grows_score_and_respawns():
    engine = Engine({}, best=0)
    head = engine.snake[0]
    engine.food = (head[0] + 1, head[1])
    engine.tick()
    assert engine.score == 1
    assert len(engine.snake) == 4
    assert engine.food not in engine.snake


def test_eating_food_triggers_eat_event():
    engine = Engine({}, best=0)
    head = engine.snake[0]
    engine.food = (head[0] + 1, head[1])
    assert engine.tick() == "eat"


def test_death_returns_death_event():
    engine = Engine({}, best=0)
    engine.snake = [(5, 5), (5, 6), (5, 7)]
    engine.direction = (0, 1)
    engine.pending = (0, 1)
    engine.steer((0, -1))  # rejected reversal, stays (0, 1)
    assert engine.tick() == "death"
    assert engine.dead is True


def test_reaching_ten_sets_flash_text():
    engine = Engine({}, best=0)
    engine.score = 9
    head = engine.snake[0]
    engine.food = (head[0] + 1, head[1])
    engine.tick()
    assert engine.score == 10
    assert engine.flash_text == "10 points!"
    assert engine.flash_ticks == engine_data.FLASH_TICKS


def test_flash_ticks_decrement():
    engine = Engine({}, best=0)
    engine.flash_text = "10 points!"
    engine.flash_ticks = 5
    engine.tick()
    assert engine.flash_ticks == 4


def test_eating_bonus_adds_points_and_grows():
    engine = Engine({}, best=0)
    engine.rng.random = lambda: 0.99  # disable bonus spawns
    head = engine.snake[0]
    engine.bonus = (head[0] + 1, head[1])
    engine.bonus_ticks = engine_data.BONUS_FOOD_TICKS
    engine.food = (head[0] + 2, head[1])
    before = len(engine.snake)
    engine.tick()
    assert engine.score == engine_data.BONUS_FOOD_POINTS
    assert engine.bonus is None
    assert engine.bonus_ticks == 0
    assert len(engine.snake) == before + 3


def test_speed_level_increases_with_score():
    engine = Engine({}, best=0)
    engine.food = (engine.snake[0][0] + 1, engine.snake[0][1])
    engine.tick()
    assert engine.score == 1
    assert engine.current_ms == max(engine_data.MIN_STEP_MS,
                                    engine.step_ms - 1 * engine_data.STEP_MS_DECREMENT)
    assert engine.speed_level() == 1


def test_two_player_creates_second_snake():
    engine = Engine({"two_player": True}, best=0)
    assert engine.two_player is True
    assert engine.snake2 is not None
    assert len(engine.snake2) == 3
    assert engine.score2 == 0
    engine.snake2 = [(engine.cols // 2 + 5, engine.rows // 2)]
    head = engine.snake2[0]
    engine.tick()
    assert engine.snake2[0] == (head[0] - 1, head[1])


def test_two_player_scores_are_independent():
    engine = Engine({"two_player": True}, best=0)
    engine.snake = [(10, 10), (9, 10), (8, 10)]
    engine.snake2 = [(12, 12), (13, 12), (14, 12)]
    engine.food = (11, 12)
    engine.tick()
    assert engine.score == 0
    assert engine.score2 == 1


def test_two_player_head_to_head_kills():
    engine = Engine({"two_player": True}, best=0)
    engine.snake = [(10, 10), (9, 10), (8, 10)]
    engine.snake2 = [(12, 10), (13, 10), (14, 10)]
    engine.direction = (1, 0)
    engine.pending = (1, 0)
    engine.direction2 = (-1, 0)
    engine.pending2 = (-1, 0)
    assert engine.tick() == "death"
    assert engine.dead is True


def test_obstacles_spawn_away_from_start():
    engine = Engine({"obstacles": True}, best=0)
    assert len(engine.obstacles) == engine_data.OBSTACLE_COUNT
    start = {(x, y) for x in range(engine.cols // 2 - 4, engine.cols // 2 + 4)
             for y in range(engine.rows // 2 - 2, engine.rows // 2 + 3)}
    assert not (engine.obstacles & start)
    assert engine.food not in engine.obstacles


def test_no_obstacles_by_default():
    engine = Engine({}, best=0)
    assert engine.obstacles == set()


def test_field_sizes():
    engine = Engine({"field": "Small"}, best=0)
    assert (engine.cols, engine.rows) == engine_data.FIELDS["Small"]
    engine = Engine({}, best=0)
    assert (engine.cols, engine.rows) == engine_data.FIELDS["Medium"]


def test_difficulty_sets_step_interval():
    engine = Engine({"difficulty": "Fast"}, best=0)
    assert engine.step_ms == engine_data.DIFFICULTIES["Fast"]
    engine = Engine({}, best=0)
    assert engine.step_ms == engine_data.STEP_MS