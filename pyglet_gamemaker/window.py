"""Module holding window class.

Use `~pgm.Window` instead of `~pgm.window.Window`
"""

from __future__ import annotations

import itertools
from typing import TYPE_CHECKING

import pyglet
from pyglet.window import Window as PygletWin

from pyglet_gamemaker.collision.hitbox import Hitbox
from pyglet_gamemaker.collision.trigger import Trigger
from pyglet_gamemaker.types import TriggerInteractType

from .camera import Camera

if TYPE_CHECKING:
	from typing import Any

	from pyglet.display.base import Display, Screen, ScreenMode
	from pyglet.gl.base import Config, Context

	from .scene import Scene
	from .types import EventHandler


class Window(PygletWin):  # type: ignore[misc]
	"""The main window that stores the scenes and runs the game.

	The way scenes communicate is through event dispatches. Each scene dispatches
	`on_scene_change` to the window with the new Scene name. extra arguments can also be passed
	if data transfer is necessary. Each Scene also gets a copy of the window object, so data can be
	transferred in that way as well.

	Add scenes using `.add_scene()` and remove using `.pop_scene()`.

	Use `.run()` to run the program.
	"""

	#* CONSTS
	PHYSICS_FPS: float = 60

	#* Instance vars
	scenes: dict[str, Scene]
	"""Stores all the scenes in the game"""
	scene: str = ''
	"""The currently running scene"""
	subscene: Scene | None = None
	"""The currently running subscene"""
	centered: bool
	"""If True, the window is centered. Do not set."""
	triggers: dict[str, set[Trigger | Hitbox]]
	"""All triggers to have automatic collision detection, by scene"""

	def __init__(
		self,
		width: int | None = None,
		height: int | None = None,
		center_window: bool = True,
		caption: str | None = None,
		resizable: bool = False,
		style: str | None = PygletWin.WINDOW_STYLE_DEFAULT,
		fullscreen: bool = False,
		visible: bool = True,
		vsync: bool = True,
		file_drops: bool = False,
		display: Display | None = None,
		screen: Screen | None = None,
		config: Config | None = None,
		context: Context | None = None,
		mode: ScreenMode | None = None,
		camera: Camera | None = None,
		**kwargs: EventHandler,
	) -> None:
		"""Create a Window object.

		Copied from `~pyglet.window.BaseWindow`

		Args:
			width (int, optional):
				Width of the window, in pixels.
				Defaults to 960, or the screen width if ``fullscreen`` is True.
			height (int, optional):
				Height of the window, in pixels.
				Defaults to 540, or the screen height if ``fullscreen`` is True.
			center_window (bool, optional):
				If True, center the window on the screen.
				Defaults to True.
			caption (str, optional):
				Initial caption (title) of the window.
				Defaults to ``sys.argv[0]``.
			resizable (bool, optional):
				If True, the window will be resizable.
				Defaults to False.
			style (str, optional):
				One of the ``~pyglet.window.Window.WINDOW_STYLE_*`` constants specifying
				the border style of the window.
			fullscreen (bool, optional):
				If True, the window will cover the entire screen rather than floating.
				Defaults to False.
			visible (bool, optional):
				Determines if the window is visible immediately after creation.
				Defaults to True.
				Set this to False if you would like to change attributes of the window
				before having it appear to the user.
			vsync (bool, optional):
				If True, buffer flips are synchronised to the primary screen's
				vertical retrace, eliminating flicker.
			file_drops (bool, optional):
				If True, the Window will accept files being dropped into it and call
				the ``on_file_drop`` event.
			display (Display, optional):
				The display device to use. Useful only under X11.
			screen (Screen, optional):
				The screen to use, if in fullscreen.
			config (Config, optional):
				Either a template from which to create a complete config, or a
				complete config.
			context (Context, optional):
				The context to attach to this window. The context must not already
				be attached to another window.
			mode (ScreenMode, optional):
				The screen will be switched to this mode if `fullscreen` is True.
				If None, an appropriate mode is selected to accommodate ``width``
				and ``height``.
			camera (Camera, optional):
				Optional Camera object to be used with the window.
				If None, uses defalut Camera.
			**kwargs (EventHandler):
				Any extra arguments to add to pyglet window constructor.
				Read `pyglet.window.Window` documentation or see
				https://pyglet.readthedocs.io/en/latest/programming_guide/windowing.html
				for more.
		"""
		super().__init__(
			width,
			height,
			caption,
			resizable,
			style,
			fullscreen,
			visible,
			vsync,
			file_drops,
			display,
			screen,
			config,
			context,
			mode,
			**kwargs,
		)

		self.scenes = {}
		self.triggers = {}

		# Center if requested
		self.centered = center_window
		if center_window:
			self.set_location(
				(self.screen.width - self.width) // 2,
				(self.screen.height - self.height) // 2,
			)

		# Set camera to either user-provided one or new one
		if camera:
			self.camera = camera
			camera.set_window(self)
		else:
			self.camera = Camera(self)

		self.register_event_type('on_window_close')
		pyglet.app.event_loop.set_handler('on_window_close', self._on_window_close)

	def run(self, start_scene: str | None = None) -> None:
		"""Run the game.

		Args:
			start_scene (str, optional):
				The scene to start on.
				Defaults to first scene added.
		"""
		if not self.scenes:
			raise RuntimeError('Window must have at least 1 scene!')

		# Set start scene if needed
		self.scene = start_scene or self.scene

		# Enable beginning scene
		self.scenes[self.scene].enable()

		pyglet.clock.schedule_interval(self._physics_loop, 1 / self.PHYSICS_FPS)
		pyglet.app.run()

	def _physics_loop(self, dt: float) -> None:
		for t1, t2 in itertools.combinations(self.triggers[self.scene], 2):
			if not isinstance(t1, Trigger):
				t1 = t1.trigger
			if not isinstance(t2, Trigger):
				t2 = t2.trigger
			if t1 is t2:
				continue

			collided, MTV = t1.collide(t2)
			# If COLLIDE type, auto-move
			if collided and MTV and t1.tags.get_collision_level(t2.tags) == TriggerInteractType.COLLIDE:  # fmt: skip
				t1.pos += MTV  # type: ignore[assignment]

	def on_draw(self) -> None:  # noqa: D102
		self.clear()
		self.scenes[self.scene].batch.draw()
		if self.subscene is not None:
			self.subscene.batch.draw()

	def _on_window_close(self, window: Window) -> None:
		"""Run when window closed. Used to disable running scene."""
		self.scenes[self.scene].disable()
		if self.subscene is not None:
			self.subscene.disable()

	def add_scene(self, scene: Scene) -> None:
		"""Add a scene to the game."""
		self.scenes[scene.name] = scene
		self.triggers[scene.name] = set()
		scene.set_window(self)
		scene.disable()

		# Sets default scene
		if self.scene == '':
			self.scene = scene.name

	def pop_scene(self, name: str) -> Scene:
		"""Pop a scene (by name) from the game."""
		return self.scenes.pop(name)

	def add_trigger(self, scene: Scene, trigger: Trigger) -> None:
		"""Add a trigger to the physics backend for automatic collision detection.

		Args:
			scene (Scene | None):
				The scene trigger is in.
			trigger (Trigger):
				The trigger to add
		"""
		self.triggers.setdefault(scene.name, set())
		self.triggers[scene.name].add(trigger)

	def _change_scene(self, new_scene: str, *args: Any, **kwargs: Any) -> None:
		# Run when the scene needs to be changed to a new one
		# 	Arbitrary data can be passed if more information is needed

		# Disable previous scene
		self.scenes[self.scene].set_subscene(None)
		self.scenes[self.scene].disable()
		# Update scene
		self.scene = new_scene
		# Enable new scene
		self.scenes[self.scene].enable(*args, **kwargs)

	def _set_subscene(self, scene: Scene | None) -> None:
		"""Set the subscene of the current scene to the given scene."""
		if self.subscene is not None:
			self.subscene.disable()
		self.subscene = scene
		if self.subscene is not None:
			self.subscene.enable()
