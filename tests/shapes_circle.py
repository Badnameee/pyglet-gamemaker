from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

import math
from typing import Any

import pyglet
from pyglet.window import key

from pyglet_gamemaker import colors
from pyglet_gamemaker.collision.hitbox import HitboxCircle
from pyglet_gamemaker.scene import Scene
from pyglet_gamemaker.types import TriggerStatus
from pyglet_gamemaker.window import Window


class Scene1(Scene):
	def initialize(self):
		self.circle = HitboxCircle(
			'hbc1',
			100,
			100,
			50,
			colors.WHITE,
			window,
			self,
			self.batch,
			self.main_group,
		)
		self.circle2 = HitboxCircle(
			'hbc2', 300, 300, 50, colors.RED, window, self, self.batch, self.main_group
		)

		self.pressed = key.KeyStateHandler()

		self.window.push_handlers(self)
		self.window.push_handlers(self.pressed)

	def update(self, dt):
		if self.pressed[key.LEFT]:
			self.circle.angle += math.pi * dt
		if self.pressed[key.RIGHT]:
			self.circle.angle -= math.pi * dt

		if self.circle.trigger.status & TriggerStatus.TRIGGER_HIT:
			self.circle.render.opacity = 255
		else:
			self.circle.render.opacity = 128

	def on_mouse_motion(self, x, y, dx, dy):
		self.circle.pos = x, y
		# print(self.circle)

	def on_key_press(self, symbol, modifiers):
		if symbol == key.A:
			self.circle.anchor_x -= 10
		elif symbol == key.D:
			self.circle.anchor_x += 10
		elif symbol == key.W:
			self.circle.anchor_y += 10
		elif symbol == key.S:
			self.circle.anchor_y -= 10
		elif symbol == key.LEFT:
			self.circle.angle -= 0.1
		elif symbol == key.RIGHT:
			self.circle.angle += 0.1
		else:
			return

		print(self.circle)

	def on_trigger_overlap_enter(self, t1, t2, MTV):
		print(f'Overlap Enter: "{t1.ID}", "{t2.ID}"')

	def on_trigger_overlap_exit(self, t1, t2):
		print(f'Overlap Exit: "{t1.ID}", "{t2.ID}"')

	def disable(self):
		pyglet.clock.unschedule(self.update)

	def enable(self, *args: Any, **kwargs: Any):
		pyglet.clock.schedule_interval(self.update, 1 / 60)


window = Window(640, 480)
window.add_scene(Scene1('Scene'))
window.run()
