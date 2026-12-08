"""Unit tests for the fishing game's core logic.

Run from the folder that contains the game's .py files:

    pip install pytest pygame numpy
    pytest -v

Everything runs headless: no window, no audio device and no asset files are
needed (images/sounds are stubbed where a class would normally load them).

Covered units (each with boundary / invalid / empty-state cases):
    Player.hook_fish, Player.sell_fish, Player.lose_fish, Player.fish_hooked
    save.save_game, save.load_game
    SceneManager (add / switch / quit)
    Button.draw, Button.wait_for_release
    Minigame.start, .finished, .failed, .update, .spawn_popup,
        .remove_finished_popup, .handle_input, .handle_event
    popups.left_click, PhonePopup, BaitPopup, SeagullPopup
    sound.play_random, sound.load_sounds, sound.load_8bit_sound
"""
import json
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy
import pygame
import pytest

import minigame
import player as player_module
import popups
import save
import sound
from button import Button
from data import AREAS, FISH
from minigame import Minigame, TIME_LIMIT, POPUP_COOLDOWN, POPUP_CHANCE
from player import Player
from scene import Scene, SceneManager


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def mouse_down(pos, button=1):
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=button, pos=pos)


def mouse_up(pos, button=1):
    return pygame.event.Event(pygame.MOUSEBUTTONUP, button=button, pos=pos)


def mouse_move(pos):
    return pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(1, 0, 0))


def key_down(key):
    return pygame.event.Event(pygame.KEYDOWN, key=key)


@pytest.fixture
def stub_images(monkeypatch):
    """popups.load_image normally needs a display; return a plain Surface."""
    monkeypatch.setattr(popups, "load_image", lambda path, size: pygame.Surface(size))


# ==========================================================================
# Player
# ==========================================================================
class TestPlayer:
    def test_new_player_empty_state(self):
        p = Player()
        assert p.money == 0
        assert p.area == "pond"
        assert p.line_cast is False
        assert p.hooked_fish is None
        assert p.fish_hooked is False

    def test_fish_hooked_property_tracks_hooked_fish(self):
        p = Player()
        p.hooked_fish = "bass"
        assert p.fish_hooked is True
        p.hooked_fish = None
        assert p.fish_hooked is False

    def test_hook_fish_picks_only_fish_from_current_area(self):
        random_seeded = __import__("random").Random(1234)
        p = Player()
        for _ in range(200):
            p.hooked_fish = None
            player_module.random.seed(random_seeded.random())
            p.hook_fish()
            assert p.hooked_fish in AREAS["pond"]["fish"]

    def test_hook_fish_respects_weights_statistically(self):
        player_module.random.seed(42)
        p = Player()
        counts = {"crappie": 0, "bass": 0}
        for _ in range(2000):
            p.hook_fish()
            counts[p.hooked_fish] += 1
        # pond weights are 80/20: both appear, crappie clearly dominates
        assert counts["bass"] > 0
        assert counts["crappie"] > counts["bass"] * 2

    def test_hook_fish_zero_weight_fish_is_never_chosen(self, monkeypatch):
        monkeypatch.setitem(AREAS, "lake", {"fish": {"crappie": 0, "bass": 1}})
        p = Player()
        p.area = "lake"
        for _ in range(100):
            p.hook_fish()
            assert p.hooked_fish == "bass"

    def test_hook_fish_single_fish_area(self, monkeypatch):
        monkeypatch.setitem(AREAS, "tank", {"fish": {"crappie": 1}})
        p = Player()
        p.area = "tank"
        p.hook_fish()
        assert p.hooked_fish == "crappie"

    def test_hook_fish_unknown_area_raises(self):
        p = Player()
        p.area = "atlantis"
        with pytest.raises(KeyError):
            p.hook_fish()
        assert p.hooked_fish is None

    def test_hook_fish_empty_area_raises_and_hooks_nothing(self, monkeypatch):
        monkeypatch.setitem(AREAS, "dry", {"fish": {}})
        p = Player()
        p.area = "dry"
        with pytest.raises(IndexError):
            p.hook_fish()
        assert p.hooked_fish is None

    def test_hook_fish_all_zero_weights_raises(self, monkeypatch):
        monkeypatch.setitem(AREAS, "dead", {"fish": {"crappie": 0, "bass": 0}})
        p = Player()
        p.area = "dead"
        with pytest.raises(ValueError):
            p.hook_fish()
        assert p.hooked_fish is None

    @pytest.mark.parametrize("fish", list(FISH))
    def test_sell_fish_adds_exact_value_and_resets_state(self, fish):
        p = Player()
        p.hooked_fish = fish
        p.line_cast = True
        p.sell_fish()
        assert p.money == FISH[fish]["value"]
        assert p.hooked_fish is None
        assert p.line_cast is False

    def test_sell_fish_accumulates_money(self):
        p = Player()
        p.money = 995
        p.hooked_fish = "bass"
        p.sell_fish()
        assert p.money == 995 + FISH["bass"]["value"]

    def test_sell_fish_with_nothing_hooked_raises_and_keeps_money(self):
        p = Player()
        p.money = 50
        p.line_cast = True
        with pytest.raises(KeyError):
            p.sell_fish()
        assert p.money == 50
        assert p.line_cast is True  # state untouched on failure

    def test_sell_fish_unknown_fish_raises(self):
        p = Player()
        p.hooked_fish = "kraken"
        with pytest.raises(KeyError):
            p.sell_fish()
        assert p.money == 0

    def test_lose_fish_clears_state_without_paying(self):
        p = Player()
        p.money = 20
        p.hooked_fish = "bass"
        p.line_cast = True
        p.lose_fish()
        assert p.money == 20
        assert p.hooked_fish is None
        assert p.line_cast is False

    def test_lose_fish_is_idempotent_on_empty_state(self):
        p = Player()
        p.lose_fish()
        p.lose_fish()
        assert p.hooked_fish is None
        assert p.line_cast is False
        assert p.money == 0


# ==========================================================================
# save.py
# ==========================================================================
class TestSave:
    @pytest.fixture(autouse=True)
    def temp_save_file(self, tmp_path, monkeypatch):
        self.path = tmp_path / "save.json"
        monkeypatch.setattr(save, "SAVE_FILE", str(self.path))

    def write_raw(self, text):
        self.path.write_text(text)

    def test_round_trip(self):
        p = Player()
        p.money = 123
        save.save_game(p)
        loaded = Player()
        save.load_game(loaded)
        assert loaded.money == 123
        assert loaded.area == "pond"

    def test_save_writes_expected_json_and_leaves_no_temp_file(self):
        p = Player()
        p.money = 7
        save.save_game(p)
        assert json.loads(self.path.read_text()) == {"money": 7, "area": "pond"}
        assert not os.path.exists(str(self.path) + ".tmp")

    def test_save_overwrites_previous_save(self):
        p = Player()
        p.money = 1
        save.save_game(p)
        p.money = 999
        save.save_game(p)
        assert json.loads(self.path.read_text())["money"] == 999

    def test_save_zero_money_is_saved_not_skipped(self):
        save.save_game(Player())
        assert json.loads(self.path.read_text())["money"] == 0

    def test_failed_replace_keeps_old_save_intact(self, monkeypatch):
        p = Player()
        p.money = 10
        save.save_game(p)
        p.money = 500

        def boom(src, dst):
            raise OSError("disk exploded")

        monkeypatch.setattr(save.os, "replace", boom)
        with pytest.raises(OSError):
            save.save_game(p)
        assert json.loads(self.path.read_text())["money"] == 10

    def test_load_missing_file_leaves_player_unchanged_and_silent(self, capsys):
        p = Player()
        p.money = 5
        save.load_game(p)
        assert p.money == 5
        assert capsys.readouterr().out == ""

    @pytest.mark.parametrize("content", ["", "not json", '{"money": 5,', "[]", "null", "42"])
    def test_load_corrupt_or_wrong_shape_file_is_ignored(self, content, capsys):
        self.write_raw(content)
        p = Player()
        p.money = 5
        save.load_game(p)
        assert p.money == 5
        assert p.area == "pond"
        assert "Could not load save file" in capsys.readouterr().out

    @pytest.mark.parametrize("data", [{"area": "pond"}, {"money": 5}])
    def test_load_missing_key_leaves_player_unchanged(self, data):
        self.write_raw(json.dumps(data))
        p = Player()
        p.money = 9
        save.load_game(p)
        assert p.money == 9

    @pytest.mark.parametrize("bad_money", ["abc", None, [1], {"a": 1}])
    def test_load_invalid_money_type_leaves_player_unchanged(self, bad_money):
        self.write_raw(json.dumps({"money": bad_money, "area": "pond"}))
        p = Player()
        p.money = 9
        save.load_game(p)
        assert p.money == 9

    def test_load_numeric_string_money_is_coerced(self):
        self.write_raw(json.dumps({"money": "42", "area": "pond"}))
        p = Player()
        save.load_game(p)
        assert p.money == 42

    def test_load_float_money_is_truncated_to_int(self):
        self.write_raw(json.dumps({"money": 3.9, "area": "pond"}))
        p = Player()
        save.load_game(p)
        assert p.money == 3
        assert isinstance(p.money, int)

    def test_load_unknown_area_falls_back_but_still_loads_money(self):
        self.write_raw(json.dumps({"money": 77, "area": "atlantis"}))
        p = Player()
        save.load_game(p)
        assert p.money == 77
        assert p.area == "pond"

    def test_load_unhashable_area_is_rejected_whole_save(self):
        self.write_raw(json.dumps({"money": 77, "area": ["pond"]}))
        p = Player()
        p.money = 1
        save.load_game(p)
        assert p.money == 1  # nothing half-applied

    def test_load_negative_money_current_behaviour(self):
        """Characterisation test: negatives are accepted today.
        If you add validation (money >= 0), flip this assertion."""
        self.write_raw(json.dumps({"money": -5, "area": "pond"}))
        p = Player()
        save.load_game(p)
        assert p.money == -5


# ==========================================================================
# SceneManager
# ==========================================================================
class RecordingScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.entered = 0

    def on_enter(self):
        self.entered += 1


class TestSceneManager:
    def test_initial_state(self):
        m = SceneManager()
        assert m.running is True
        assert m.current is None
        assert m.scenes == {}

    def test_switch_sets_current_and_calls_on_enter(self):
        m = SceneManager()
        a = RecordingScene(m)
        m.add("a", a)
        m.switch("a")
        assert m.current is a
        assert a.entered == 1

    def test_switching_to_same_scene_calls_on_enter_again(self):
        m = SceneManager()
        a = RecordingScene(m)
        m.add("a", a)
        m.switch("a")
        m.switch("a")
        assert a.entered == 2

    def test_switch_to_unknown_scene_raises_and_keeps_current(self):
        m = SceneManager()
        a = RecordingScene(m)
        m.add("a", a)
        m.switch("a")
        with pytest.raises(KeyError):
            m.switch("nope")
        assert m.current is a
        assert a.entered == 1

    def test_adding_same_name_replaces_scene(self):
        m = SceneManager()
        old, new = RecordingScene(m), RecordingScene(m)
        m.add("a", old)
        m.add("a", new)
        m.switch("a")
        assert m.current is new
        assert old.entered == 0

    def test_quit_stops_running_and_is_idempotent(self):
        m = SceneManager()
        m.quit()
        m.quit()
        assert m.running is False


# ==========================================================================
# Button
# ==========================================================================
class TestButton:
    @pytest.fixture
    def mouse(self, monkeypatch):
        state = {"pressed": False, "pos": (0, 0)}
        monkeypatch.setattr(pygame.mouse, "get_pressed", lambda: (state["pressed"], False, False))
        monkeypatch.setattr(pygame.mouse, "get_pos", lambda: state["pos"])
        return state

    @pytest.fixture
    def button(self):
        return Button(100, 100, pygame.Surface((40, 20)), 1)  # rect 100..140 x 100..120

    @pytest.fixture
    def surface(self):
        return pygame.Surface((300, 300))

    def test_scale_resizes_and_truncates_to_int(self):
        b = Button(0, 0, pygame.Surface((15, 9)), 0.5)
        assert b.rect.size == (7, 4)

    def test_double_scale(self):
        b = Button(0, 0, pygame.Surface((15, 9)), 2)
        assert b.rect.size == (30, 18)

    def test_center_flag_changes_anchor(self):
        topleft = Button(100, 100, pygame.Surface((40, 20)), 1)
        centered = Button(100, 100, pygame.Surface((40, 20)), 1, center=True)
        assert topleft.rect.topleft == (100, 100)
        assert centered.rect.center == (100, 100)

    def test_no_click_when_mouse_not_pressed(self, button, surface, mouse):
        mouse["pos"] = (110, 110)
        assert button.draw(surface) is False

    def test_click_inside_fires_once_while_held(self, button, surface, mouse):
        mouse.update(pressed=True, pos=(110, 110))
        assert button.draw(surface) is True
        assert button.draw(surface) is False  # still held
        assert button.draw(surface) is False

    def test_click_again_after_release(self, button, surface, mouse):
        mouse.update(pressed=True, pos=(110, 110))
        assert button.draw(surface) is True
        mouse["pressed"] = False
        button.draw(surface)
        mouse["pressed"] = True
        assert button.draw(surface) is True

    def test_click_outside_does_not_fire(self, button, surface, mouse):
        mouse.update(pressed=True, pos=(10, 10))
        assert button.draw(surface) is False

    def test_edge_pixels(self, button, surface, mouse):
        """Rect.collidepoint includes top-left, excludes bottom-right."""
        mouse.update(pressed=True, pos=(139, 119))  # last inside pixel
        assert button.draw(surface) is True
        mouse["pressed"] = False
        button.draw(surface)
        mouse.update(pressed=True, pos=(140, 120))  # first outside pixel
        assert button.draw(surface) is False

    def test_wait_for_release_blocks_carry_over_click(self, button, surface, mouse):
        """Menu 'Play' click must not instantly trigger a button in the next scene."""
        mouse.update(pressed=True, pos=(110, 110))
        button.wait_for_release()
        assert button.draw(surface) is False   # still held from previous scene
        mouse["pressed"] = False
        assert button.draw(surface) is False
        mouse["pressed"] = True
        assert button.draw(surface) is True    # fresh click works

    def test_wait_for_release_without_hover_does_not_break_button(self, button, surface, mouse):
        button.wait_for_release()
        mouse["pressed"] = False
        button.draw(surface)                   # release clears the flag
        mouse.update(pressed=True, pos=(110, 110))
        assert button.draw(surface) is True


# ==========================================================================
# popups.left_click
# ==========================================================================
class TestLeftClick:
    def test_left_button_down(self):
        assert popups.left_click(mouse_down((0, 0), 1)) is True

    @pytest.mark.parametrize("button", [2, 3, 4, 5])
    def test_other_buttons_rejected(self, button):
        assert popups.left_click(mouse_down((0, 0), button)) is False

    def test_mouse_up_rejected(self):
        assert popups.left_click(mouse_up((0, 0), 1)) is False

    def test_keydown_rejected(self):
        assert popups.left_click(key_down(pygame.K_UP)) is False


# ==========================================================================
# Popups
# ==========================================================================
class TestPopupBase:
    def test_rect_is_centered_and_sized(self):
        p = popups.Popup((400, 300))
        assert p.rect.size == popups.Popup.SIZE
        assert p.rect.center == (400, 300)
        assert p.done is False

    def test_base_handle_event_ignores_everything(self):
        p = popups.Popup((400, 300))
        assert p.handle_event(mouse_down((400, 300))) is None
        assert p.done is False


class TestPhonePopup:
    def test_caller_is_valid(self, stub_images):
        for _ in range(30):
            assert popups.PhonePopup((400, 300)).caller in popups.PhonePopup.CALLERS

    def test_clicking_decline_button_finishes(self, stub_images):
        p = popups.PhonePopup((400, 300))
        assert p.handle_event(mouse_down(p.button.center)) == "hit"
        assert p.done is True

    def test_click_next_to_button_does_nothing(self, stub_images):
        p = popups.PhonePopup((400, 300))
        outside = (p.button.right + 1, p.button.centery)
        assert p.handle_event(mouse_down(outside)) is None
        assert p.done is False

    def test_right_click_on_button_does_nothing(self, stub_images):
        p = popups.PhonePopup((400, 300))
        assert p.handle_event(mouse_down(p.button.center, button=3)) is None
        assert p.done is False

    def test_mouse_up_on_button_does_nothing(self, stub_images):
        p = popups.PhonePopup((400, 300))
        assert p.handle_event(mouse_up(p.button.center)) is None
        assert p.done is False

    def test_button_sits_inside_phone_panel(self, stub_images):
        p = popups.PhonePopup((400, 300))
        assert p.rect.contains(p.button)


class TestBaitPopup:
    @pytest.fixture
    def popup(self, stub_images):
        return popups.BaitPopup((400, 300))

    def grab(self, popup):
        popup.handle_event(mouse_down(popup.bait.center))

    def test_bait_starts_inside_panel_and_outside_box(self, popup):
        for _ in range(50):
            p = popups.BaitPopup((400, 300))
            assert p.rect.contains(p.bait)
            assert not p.box.collidepoint(p.bait.center)

    def test_clicking_bait_starts_drag(self, popup):
        self.grab(popup)
        assert popup.dragging is True

    def test_clicking_empty_space_does_not_start_drag(self, popup):
        popup.handle_event(mouse_down((0, 0)))
        assert popup.dragging is False

    def test_right_click_on_bait_does_not_drag(self, popup):
        popup.handle_event(mouse_down(popup.bait.center, button=3))
        assert popup.dragging is False

    def test_motion_without_drag_does_not_move_bait(self, popup):
        before = popup.bait.center
        popup.handle_event(mouse_move((5, 5)))
        assert popup.bait.center == before

    def test_drag_moves_bait_with_cursor_offset(self, popup):
        self.grab(popup)
        start = popup.bait.center
        popup.handle_event(mouse_move((start[0] + 5, start[1] + 3)))
        assert popup.bait.center == (start[0] + 5, start[1] + 3)

    def test_drag_is_clamped_to_panel(self, popup):
        self.grab(popup)
        popup.handle_event(mouse_move((-5000, -5000)))
        assert popup.rect.contains(popup.bait)
        popup.handle_event(mouse_move((9000, 9000)))
        assert popup.rect.contains(popup.bait)

    def test_drop_on_box_wins(self, popup):
        self.grab(popup)
        popup.handle_event(mouse_move(popup.box.center))
        assert popup.handle_event(mouse_up(popup.box.center)) == "hit"
        assert popup.done is True
        assert popup.dragging is False

    def test_drop_elsewhere_is_miss_and_bait_returns(self, popup):
        self.grab(popup)
        popup.handle_event(mouse_move((popup.rect.left + 5, popup.rect.top + 5)))
        assert popup.handle_event(mouse_up((0, 0))) == "miss"
        assert popup.done is False
        assert popup.bait.center == popup.start

    def test_release_without_dragging_is_ignored(self, popup):
        assert popup.handle_event(mouse_up((0, 0))) is None
        assert popup.done is False

    def test_right_button_release_does_not_drop(self, popup):
        self.grab(popup)
        assert popup.handle_event(mouse_up(popup.box.center, button=3)) is None
        assert popup.dragging is True

    def test_on_covered_cancels_drag_and_resets_bait(self, popup):
        self.grab(popup)
        popup.handle_event(mouse_move((popup.rect.right, popup.rect.bottom)))
        popup.on_covered()
        assert popup.dragging is False
        assert popup.bait.center == popup.start


class TestSeagullPopup:
    @pytest.fixture
    def popup(self, stub_images):
        return popups.SeagullPopup((400, 300))

    @pytest.fixture
    def left_gull(self, stub_images, monkeypatch):
        monkeypatch.setattr(popups.random, "choice", lambda seq: -1)
        return popups.SeagullPopup((400, 300))

    def test_initial_direction_sets_start_side(self, stub_images, monkeypatch):
        monkeypatch.setattr(popups.random, "choice", lambda seq: -1)
        going_left = popups.SeagullPopup((400, 300))
        assert going_left.x == going_left.rect.right - 40
        monkeypatch.setattr(popups.random, "choice", lambda seq: 1)
        going_right = popups.SeagullPopup((400, 300))
        assert going_right.x == going_right.rect.left + 40

    def test_move_zero_dt_does_not_change_x(self, left_gull):
        x = left_gull.x
        left_gull.move(0)
        assert left_gull.x == x

    def test_move_advances_by_speed_times_dt(self, left_gull):
        x = left_gull.x
        left_gull.move(0.1)
        assert left_gull.x == pytest.approx(x - left_gull.speed * 0.1)

    def test_bounces_and_clamps_at_right_wall(self, popup):
        half = popup.GULL_SIZE[0] / 2
        popup.direction = 1
        popup.x = popup.rect.right - half - 1
        popup.move(10)  # huge step overshoots the wall
        assert popup.direction == -1
        assert popup.x == popup.rect.right - half

    def test_bounces_and_clamps_at_left_wall(self, popup):
        half = popup.GULL_SIZE[0] / 2
        popup.direction = -1
        popup.x = popup.rect.left + half + 1
        popup.move(10)
        assert popup.direction == 1
        assert popup.x == popup.rect.left + half

    def test_gull_never_leaves_panel_horizontally(self, popup):
        for _ in range(500):
            popup.update(0.05)
            assert popup.rect.left <= popup.gull.left
            assert popup.gull.right <= popup.rect.right

    def test_hit_speeds_up_and_reverses(self, popup):
        popup.direction = 1
        speed = popup.speed
        assert popup.handle_event(mouse_down(popup.gull.center)) == "hit"
        assert popup.hits == 1
        assert popup.speed == speed + popup.SPEED_UP
        assert popup.direction == -1
        assert popup.done is False

    def test_done_exactly_on_third_hit(self, popup):
        for expected_hits in (1, 2, 3):
            assert popup.done is False
            popup.handle_event(mouse_down(popup.gull.center))
            assert popup.hits == expected_hits
        assert popup.done is True

    def test_click_on_panel_but_not_gull_is_miss(self, popup):
        corner = (popup.rect.left + 2, popup.rect.top + 2)
        assert not popup.gull.collidepoint(corner)
        assert popup.handle_event(mouse_down(corner)) == "miss"
        assert popup.hits == 0
        assert popup.done is False

    def test_click_outside_panel_is_ignored(self, popup):
        assert popup.handle_event(mouse_down((0, 0))) is None
        assert popup.hits == 0

    def test_right_click_on_gull_is_ignored(self, popup):
        assert popup.handle_event(mouse_down(popup.gull.center, button=3)) is None
        assert popup.hits == 0


# ==========================================================================
# Minigame
# ==========================================================================
class FakePopup:
    """Stands in for a real popup so Minigame logic is tested in isolation."""
    VOICE = "fake"

    def __init__(self, center=(0, 0)):
        self.center = center
        self.done = False
        self.covered = 0
        self.updates = []
        self.events = []
        self.result = None

    def on_covered(self):
        self.covered += 1

    def update(self, dt):
        self.updates.append(dt)

    def handle_event(self, event):
        self.events.append(event)
        return self.result


@pytest.fixture
def game(monkeypatch):
    class FakeImage:
        def convert_alpha(self):
            return pygame.Surface((10, 10))

    monkeypatch.setattr(pygame.image, "load", lambda path: FakeImage())
    monkeypatch.setattr(minigame, "load_sounds", lambda folder: [])
    monkeypatch.setattr(minigame, "POPUP_TYPES", [FakePopup])
    g = Minigame()
    g.hit_sounds = ["hit"]
    g.miss_sounds = ["miss"]
    return g


@pytest.fixture
def played(monkeypatch):
    calls = []
    monkeypatch.setattr(minigame, "play_random", lambda sounds, channel=None: calls.append(sounds[0]))
    return calls


class TestMinigameState:
    def test_fresh_minigame_is_empty_and_counts_as_finished(self, game):
        assert game.inputs == []
        assert game.finished is True
        assert game.failed is False

    def test_start_builds_sequence_of_valid_directions(self, game):
        game.start(5)
        assert len(game.inputs) == 5
        assert all(d in popups.DIRECTIONS for d in game.inputs)
        assert game.time_left == TIME_LIMIT
        assert game.correct_count == 0
        assert game.finished is False
        assert game.failed is False

    def test_start_resets_previous_round(self, game):
        game.popups = [FakePopup()]
        game.correct_count = 9
        game.popup_cooldown = 5
        game.time_left = 1
        game.start(3)
        assert game.popups == []
        assert game.correct_count == 0
        assert game.popup_cooldown == 0
        assert game.time_left == TIME_LIMIT

    def test_start_zero_length_is_instantly_finished(self, game):
        game.start(0)
        assert game.finished is True

    def test_failed_boundary_at_exactly_zero(self, game):
        game.start(3)
        game.time_left = 0.0001
        assert game.failed is False
        game.time_left = 0
        assert game.failed is True
        game.time_left = -3
        assert game.failed is True

    def test_finished_round_is_never_failed_even_if_time_ran_out(self, game):
        game.inputs = []
        game.time_left = -10
        assert game.finished is True
        assert game.failed is False


class TestMinigameHandleInput:
    def test_correct_input_advances_and_scores(self, game, played):
        game.inputs = ["up", "down"]
        game.handle_input("up")
        assert game.inputs == ["down"]
        assert game.correct_count == 1
        assert played == ["hit"]

    def test_wrong_input_consumes_prompt_and_adds_three_penalty_prompts(self, game, played):
        game.inputs = ["up", "down"]
        game.handle_input("left")
        assert len(game.inputs) == 1 + 3
        assert game.inputs[0] == "down"
        assert all(d in popups.DIRECTIONS for d in game.inputs)
        assert game.correct_count == 0
        assert played == ["miss"]

    def test_last_correct_input_finishes_round(self, game, played):
        game.inputs = ["right"]
        game.handle_input("right")
        assert game.finished is True
        assert game.correct_count == 1

    def test_last_wrong_input_does_not_finish_round(self, game, played):
        game.inputs = ["right"]
        game.handle_input("left")
        assert game.finished is False
        assert len(game.inputs) == 3

    def test_input_with_no_prompts_raises(self, game, played):
        with pytest.raises(IndexError):
            game.handle_input("up")
        assert played == []


class TestMinigameHandleEvent:
    @pytest.fixture(autouse=True)
    def running_clock(self, game):
        game.time_left = TIME_LIMIT  # a fresh Minigame has 0s left, i.e. "failed"

    def test_arrow_and_wasd_keys_map_to_directions(self, game, played):
        pairs = {
            pygame.K_UP: "up", pygame.K_w: "up",
            pygame.K_DOWN: "down", pygame.K_s: "down",
            pygame.K_LEFT: "left", pygame.K_a: "left",
            pygame.K_RIGHT: "right", pygame.K_d: "right",
        }
        for key, direction in pairs.items():
            game.inputs = [direction, "up"]
            game.correct_count = 0
            game.handle_event(key_down(key))
            assert game.correct_count == 1, f"key {key} should map to {direction}"

    def test_unmapped_key_is_ignored(self, game, played):
        game.inputs = ["up"]
        game.handle_event(key_down(pygame.K_SPACE))
        assert game.inputs == ["up"]
        assert played == []

    def test_key_release_is_ignored(self, game, played):
        game.inputs = ["up"]
        game.handle_event(pygame.event.Event(pygame.KEYUP, key=pygame.K_UP))
        assert game.inputs == ["up"]

    def test_events_ignored_when_finished(self, game, played):
        game.inputs = []
        game.popups = [FakePopup()]
        game.handle_event(key_down(pygame.K_UP))
        assert game.popups[0].events == []
        assert played == []

    def test_events_ignored_when_failed(self, game, played):
        game.inputs = ["up"]
        game.time_left = 0
        game.handle_event(key_down(pygame.K_UP))
        assert game.inputs == ["up"]
        assert played == []

    def test_popup_on_top_captures_events_and_blocks_arrow_keys(self, game, played):
        popup = FakePopup()
        game.popups = [popup]
        game.inputs = ["up"]
        event = key_down(pygame.K_UP)
        game.handle_event(event)
        assert popup.events == [event]
        assert game.inputs == ["up"]
        assert game.correct_count == 0

    def test_only_top_popup_receives_event(self, game, played):
        bottom, top = FakePopup(), FakePopup()
        game.popups = [bottom, top]
        game.inputs = ["up"]
        game.handle_event(mouse_down((1, 1)))
        assert bottom.events == []
        assert len(top.events) == 1

    @pytest.mark.parametrize("result, expected", [("hit", ["hit"]), ("miss", ["miss"]), (None, [])])
    def test_popup_result_plays_matching_sound(self, game, played, result, expected):
        popup = FakePopup()
        popup.result = result
        game.popups = [popup]
        game.inputs = ["up"]
        game.handle_event(mouse_down((1, 1)))
        assert played == expected

    def test_finished_popup_is_removed_and_callback_gets_voice(self, game, played):
        beaten = []
        game.on_popup_beaten = beaten.append
        popup = FakePopup()
        popup.result = "hit"
        popup.done = True
        game.popups = [popup]
        game.inputs = ["up"]
        game.handle_event(mouse_down((1, 1)))
        assert game.popups == []
        assert beaten == ["fake"]


class TestRemoveFinishedPopup:
    def test_empty_stack_is_a_no_op(self, game):
        game.remove_finished_popup()
        assert game.popups == []

    def test_unfinished_popup_stays(self, game):
        popup = FakePopup()
        game.popups = [popup]
        game.remove_finished_popup()
        assert game.popups == [popup]

    def test_done_popup_removed_without_callback_does_not_crash(self, game):
        popup = FakePopup()
        popup.done = True
        game.popups = [popup]
        game.on_popup_beaten = None
        game.remove_finished_popup()
        assert game.popups == []

    def test_only_top_popup_is_checked(self, game):
        buried_done, top_active = FakePopup(), FakePopup()
        buried_done.done = True
        game.popups = [buried_done, top_active]
        game.remove_finished_popup()
        assert game.popups == [buried_done, top_active]

    def test_removing_top_exposes_next_popup(self, game):
        beaten = []
        game.on_popup_beaten = beaten.append
        below, top = FakePopup(), FakePopup()
        top.done = True
        game.popups = [below, top]
        game.remove_finished_popup()
        assert game.popups == [below]
        assert beaten == ["fake"]


class TestSpawnPopup:
    def test_first_popup_is_centered_without_shift(self, game):
        game.spawn_popup()
        assert game.popups[0].center == (minigame.CENTER_X, minigame.CENTER_Y)

    def test_stacked_popups_are_staggered(self, game):
        for _ in range(3):
            game.spawn_popup()
        assert [p.center for p in game.popups] == [
            (400, 300), (408, 292), (416, 284),
        ]

    def test_stagger_wraps_every_five_popups(self, game):
        for _ in range(6):
            game.spawn_popup()
        assert game.popups[5].center == game.popups[0].center
        assert game.popups[4].center == (400 + 32, 300 - 32)

    def test_previous_top_popup_is_told_it_was_covered(self, game):
        game.spawn_popup()
        first = game.popups[0]
        assert first.covered == 0       # nothing covered it yet
        game.spawn_popup()
        assert first.covered == 1
        assert game.popups[1].covered == 0

    def test_spawn_sets_cooldown(self, game):
        game.spawn_popup()
        assert game.popup_cooldown == POPUP_COOLDOWN


class TestMinigameUpdate:
    def test_time_and_cooldown_tick_down(self, game, monkeypatch):
        monkeypatch.setattr(minigame.random, "random", lambda: 1.0)  # never spawn
        game.start(3)
        game.popup_cooldown = 1.0
        game.update(0.25)
        assert game.time_left == pytest.approx(TIME_LIMIT - 0.25)
        assert game.popup_cooldown == pytest.approx(0.75)

    def test_spawns_popup_when_roll_succeeds_and_cooldown_expired(self, game, monkeypatch):
        game.start(3)
        monkeypatch.setattr(minigame.random, "random", lambda: 0.0)
        game.update(0.016)
        assert len(game.popups) == 1
        assert game.popup_cooldown == POPUP_COOLDOWN

    def test_roll_exactly_at_chance_does_not_spawn(self, game, monkeypatch):
        game.start(3)
        monkeypatch.setattr(minigame.random, "random", lambda: POPUP_CHANCE)
        game.update(0.016)
        assert game.popups == []

    def test_no_spawn_while_on_cooldown(self, game, monkeypatch):
        game.start(3)
        game.popup_cooldown = 5
        monkeypatch.setattr(minigame.random, "random", lambda: 0.0)
        game.update(0.016)
        assert game.popups == []

    def test_cooldown_blocks_rapid_second_spawn(self, game, monkeypatch):
        game.start(3)
        monkeypatch.setattr(minigame.random, "random", lambda: 0.0)
        game.update(0.016)
        game.update(0.016)
        assert len(game.popups) == 1

    def test_no_spawn_after_round_finished(self, game, monkeypatch):
        game.inputs = []
        monkeypatch.setattr(minigame.random, "random", lambda: 0.0)
        game.update(0.016)
        assert game.popups == []

    def test_no_spawn_once_time_has_run_out(self, game, monkeypatch):
        game.start(3)
        game.time_left = 0.01
        monkeypatch.setattr(minigame.random, "random", lambda: 0.0)
        game.update(0.5)
        assert game.failed is True
        assert game.popups == []

    def test_only_top_popup_is_updated(self, game, monkeypatch):
        monkeypatch.setattr(minigame.random, "random", lambda: 1.0)
        game.start(3)
        game.popup_cooldown = 99
        below, top = FakePopup(), FakePopup()
        game.popups = [below, top]
        game.update(0.1)
        assert below.updates == []
        assert top.updates == [0.1]

    def test_popup_finished_during_update_is_removed(self, game, monkeypatch):
        monkeypatch.setattr(minigame.random, "random", lambda: 1.0)
        game.start(3)
        game.popup_cooldown = 99
        beaten = []
        game.on_popup_beaten = beaten.append
        popup = FakePopup()
        popup.done = True
        game.popups = [popup]
        game.update(0.1)
        assert game.popups == []
        assert beaten == ["fake"]


# ==========================================================================
# sound.py
# ==========================================================================
class FakeChannel:
    def __init__(self):
        self.played = []

    def play(self, snd):
        self.played.append(snd)


class FakeSound:
    def __init__(self):
        self.play_count = 0

    def play(self):
        self.play_count += 1


class TestPlayRandom:
    def test_empty_list_is_silent_noop(self):
        sound.play_random([])                      # must not raise
        sound.play_random([], FakeChannel())

    def test_plays_the_only_sound(self):
        s = FakeSound()
        sound.play_random([s])
        assert s.play_count == 1

    def test_plays_exactly_one_of_many(self):
        sounds = [FakeSound() for _ in range(5)]
        sound.play_random(sounds)
        assert sum(s.play_count for s in sounds) == 1

    def test_uses_channel_instead_of_sound_play(self):
        s, channel = FakeSound(), FakeChannel()
        sound.play_random([s], channel)
        assert channel.played == [s]
        assert s.play_count == 0

    def test_every_sound_is_reachable(self):
        sounds = [FakeSound() for _ in range(3)]
        for _ in range(300):
            sound.play_random(sounds)
        assert all(s.play_count > 0 for s in sounds)


class TestLoadSounds:
    def test_missing_folder_returns_empty_list(self, tmp_path):
        assert sound.load_sounds(str(tmp_path / "nope")) == []

    def test_empty_folder_returns_empty_list(self, tmp_path):
        assert sound.load_sounds(str(tmp_path)) == []

    def test_only_supported_extensions_are_loaded(self, tmp_path, monkeypatch):
        for name in ["a.wav", "b.mp3", "c.ogg", "notes.txt", "d.flac"]:
            (tmp_path / name).write_bytes(b"")
        monkeypatch.setattr(sound, "load_8bit_sound", lambda path: os.path.basename(path))
        loaded = sound.load_sounds(str(tmp_path))
        assert sorted(loaded) == ["a.wav", "b.mp3", "c.ogg"]


class TestLoad8BitSound:
    @pytest.fixture(autouse=True)
    def fake_audio(self, monkeypatch):
        self.source = None
        monkeypatch.setattr(pygame.mixer, "Sound", lambda path: path)
        monkeypatch.setattr(pygame.sndarray, "array", lambda snd: self.source)
        monkeypatch.setattr(pygame.sndarray, "make_sound", lambda arr: arr)

    def test_downsamples_by_holding_every_eighth_sample(self):
        self.source = numpy.array([700] + [0] * 7 + [-1] + [0] * 7, dtype=numpy.int16)
        out = sound.load_8bit_sound("x.wav")
        assert len(out) == 16
        assert set(out[:8]) == {512}      # 700 -> 512
        assert set(out[8:]) == {-256}     # -1 floors toward -inf, not 0

    def test_output_values_are_multiples_of_step(self):
        self.source = numpy.arange(-1000, 1000, 7, dtype=numpy.int16)
        out = sound.load_8bit_sound("x.wav")
        assert (out % sound.STEP == 0).all()

    def test_length_not_multiple_of_skip_is_padded_up(self):
        self.source = numpy.arange(10, dtype=numpy.int16)  # keeps idx 0 and 8
        assert len(sound.load_8bit_sound("x.wav")) == 16

    def test_empty_sound_stays_empty(self):
        self.source = numpy.array([], dtype=numpy.int16)
        assert len(sound.load_8bit_sound("x.wav")) == 0

    def test_stereo_shape_is_preserved(self):
        self.source = numpy.zeros((16, 2), dtype=numpy.int16)
        self.source[0] = (300, -300)
        out = sound.load_8bit_sound("x.wav")
        assert out.shape == (16, 2)
        assert tuple(out[7]) == (256, -512)
