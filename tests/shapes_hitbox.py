from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

import math
from typing import Any

import pyglet
from pyglet.window import key

from pyglet_gamemaker import colors
from pyglet_gamemaker.collision.hitbox import Hitbox, HitboxCircle
from pyglet_gamemaker.scene import Scene
from pyglet_gamemaker.types import TriggerStatus
from pyglet_gamemaker.window import Window


class Scene1(Scene):
	def initialize(self):
		self.hitbox = Hitbox.from_rect(
			'hb1',
			100,
			100,
			100,
			50,
			colors.WHITE,
			scene=self,
		)
		self.hitbox2 = Hitbox.from_rect(
			'hb2',
			300,
			300,
			100,
			50,
			colors.RED,
			scene=self,
		)
		self.circle = HitboxCircle(
			'hbc',
			100,
			100,
			50,
			colors.WHITE,
			scene=self,
		)
		self.circle.disable()

		self.mode = 'rect'
		self.pressed = key.KeyStateHandler()

		self.window.push_handlers(self)
		self.window.push_handlers(self.pressed)

	def update(self, dt):
		if self.pressed[key.LEFT]:
			self.hitbox.angle += math.pi * dt
			self.circle.angle += math.pi * dt
		if self.pressed[key.RIGHT]:
			self.hitbox.angle -= math.pi * dt
			self.circle.angle -= math.pi * dt

		if self.mode == 'rect':
			if self.hitbox.trigger.status & TriggerStatus.TRIGGER_HIT:
				self.hitbox.render.opacity = 255
			else:
				self.hitbox.render.opacity = 128
		elif self.mode == 'circle':
			if self.circle.trigger.status & TriggerStatus.TRIGGER_HIT:
				self.circle.render.opacity = 255
			else:
				self.circle.render.opacity = 128

	def on_mouse_motion(self, x, y, dx, dy):
		self.hitbox.pos = x, y
		self.circle.pos = x, y
		# print(self.hitbox if self.mode == 'rect' else self.circle)

	def on_key_press(self, symbol, modifiers):
		if symbol == key.A:
			self.hitbox.anchor_x -= 10
			self.circle.anchor_x -= 10
		elif symbol == key.D:
			self.hitbox.anchor_x += 10
			self.circle.anchor_x += 10
		elif symbol == key.W:
			self.hitbox.anchor_y += 10
			self.circle.anchor_y += 10
		elif symbol == key.S:
			self.hitbox.anchor_y -= 10
			self.circle.anchor_y -= 10
		elif symbol == key.C:
			self.mode = 'circle' if self.mode == 'rect' else 'rect'
			if self.mode == 'rect':
				self.hitbox.enable()
				self.circle.disable()
			elif self.mode == 'circle':
				self.hitbox.disable()
				self.circle.enable()

		else:
			return

		print(self.hitbox if self.mode == 'rect' else self.circle)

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
