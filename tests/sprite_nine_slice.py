from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

from importlib import resources
from pathlib import Path

import pyglet
from pyglet.gl import GL_NEAREST
from pyglet.shapes import Line
from pyglet.window import key

from pyglet_gamemaker.scene import Scene
from pyglet_gamemaker.sprite.nine_slice import NineSlice, NineSliceSprite
from pyglet_gamemaker.window import Window

_tests = resources.files('tests')
_tests_media = resources.files('tests.media')
_nine_slice_path = 'Nine Slice.png'
img = pyglet.resource.image(
	Path(str(_tests_media.joinpath(_nine_slice_path)))
	.relative_to(str(_tests))
	.as_posix(),
)

pyglet.resource.path.append(str(_tests))
pyglet.resource.reindex()

pyglet.image.Texture.default_min_filter = pyglet.image.Texture.default_mag_filter = GL_NEAREST  # fmt: skip


class Scene1(Scene):
	def initialize(self):
		self.nine_slice = NineSlice(img, 25, 25, 25, 25)
		self.sprite = NineSliceSprite(
			'OG',
			self.nine_slice,
			self.window.width / 4,
			self.window.height / 2,
			batch=self.batch,
			group=self.bg_group,
			anchor=(48, 48),
			subpixel=True,
		)
		self.sprite2 = NineSliceSprite(
			'Draggable',
			self.nine_slice,
			self.window.width / 2,
			self.window.height / 2,
			batch=self.batch,
			group=self.main_group,
			anchor=('.5', '.5'),
			subpixel=True,
		)
		self.draggable = True
		self.redify = False
		self.sprite3 = NineSliceSprite(
			'Pre-Scaled',
			self.nine_slice,
			self.window.width * 3 / 4,
			self.window.height / 2,
			batch=self.batch,
			group=self.bg_group,
			anchor=(48, 48),
			subpixel=True,
		)
		self.sprite3.scale_y = 2

		# Ref lines
		self.l1 = Line(
			self.window.width / 2,
			0,
			self.window.width / 2,
			self.window.height,
			2,
			batch=self.batch,
			group=self.HUD_group,
		)
		self.l2 = Line(
			0,
			self.window.height / 2,
			self.window.width,
			self.window.height / 2,
			2,
			batch=self.batch,
			group=self.HUD_group,
		)

		self.pressed = key.KeyStateHandler()
		self.window.push_handlers(self.pressed)

	def update(self, dt):
		if self.pressed[key.D]:
			self.sprite2.rotation += 90 * dt
		if self.pressed[key.A]:
			self.sprite2.rotation -= 90 * dt

	def on_mouse_motion(self, x, y, dx, dy):
		# Allow for width setting on all 4 quadrants
		# 	Comprehension flips anchor value if on opposite side
		self.sprite2.width = abs(x - self.sprite2.x) + (
			self.sprite2.anchor_x
			if x > self.sprite2.x
			else self.sprite2.width - self.sprite2.anchor_x
		)
		self.sprite2.height = abs(y - self.sprite2.y) + (
			self.sprite2.anchor_y
			if y > self.sprite2.y
			else self.sprite2.height - self.sprite2.anchor_y
		)

		# For funsies
		if self.redify:
			red_amount = int(255 * (self.sprite2.scale_x + self.sprite2.scale_y) / 12)
			self.sprite2.color = 255, 255 - red_amount, 255 - red_amount

		print(
			f'New Scale: {self.sprite2.scale} | {self.sprite2.scale_x:.3f}, {self.sprite2.scale_y:.3f}'
		)

	def enable(self):
		pyglet.clock.schedule_interval(self.update, 1 / 60)
		if self.draggable:
			self.window.push_handlers(self.on_mouse_motion)

	def disable(self):
		pyglet.clock.unschedule(self.update)
		self.window.remove_handlers(self.on_mouse_motion)


window = Window(640, 480)
window.add_scene(Scene1('Scene'))
window.run()
