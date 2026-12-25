from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

from typing import Any

from pyglet_gamemaker.collision.rect import Rect
from pyglet_gamemaker.scene import Scene
from pyglet_gamemaker.types import TriggerMouseInteractType
from pyglet_gamemaker.window import Window


class Scene1(Scene):
	def initialize(self):
		self.r1 = Rect(
			'Test',
			100,
			100,
			300,
			300,
			(255, 0, 0),
			scene=self,
			mouse_detection=True,
		)
		self.r2 = Rect(
			'Test bg',
			100,
			100,
			300,
			300,
			(255, 0, 0, 100),
			scene=self,
			mouse_detection=False,
		)
		self.objs = []

		# Set to True to disable r1 moving and test mouse pressing
		self.test_press = False

	def on_mouse_trigger_enter(self, trigger, x, y, MTV):
		# print(f'Mouse entered {trigger.ID} @ ({x}, {y})')
		if not self.test_press:
			self.r1.pos += MTV

	def on_mouse_trigger_motion(self, trigger, x, y, MTV):
		if not self.test_press:
			self.r1.pos += MTV
			self.r1.trigger._update_mouse_collision(
				x, y, TriggerMouseInteractType.HOVER
			)

	def on_mouse_trigger_exit(self, trigger, x, y):
		# print(f'Mouse exited {trigger.ID} @ ({x}, {y})')
		if not self.test_press:
			self.r1.pos = self.r2.pos
			self.r1.trigger._update_mouse_collision(
				x, y, TriggerMouseInteractType.HOVER
			)

	def on_mouse_trigger_press(self, trigger, x, y, MTV):
		print(f'Mouse pressed {trigger.ID} @ ({x}, {y})')

	def on_mouse_trigger_release(self, trigger, x, y):
		print(f'Mouse released {trigger.ID} @ ({x}, {y})')

	def enable(self, *args: Any, **kwargs: Any): ...

	def disable(self): ...


window = Window(640, 480)
window.add_scene(Scene1('Scene'))
window.run()
