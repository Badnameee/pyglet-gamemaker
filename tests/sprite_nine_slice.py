from __future__ import annotations

import os
import sys

sys.path.append(os.getcwd())

from importlib import resources
from pathlib import Path

import pyglet
from pyglet.gl import GL_NEAREST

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
			self.nine_slice, 80, 50, 0, anchor=(48, 48), batch=self.batch, subpixel=True
		)
		self.sprite2 = NineSliceSprite(
			self.nine_slice,
			240,
			50,
			0,
			anchor=(48, 48),
			batch=self.batch,
			subpixel=True,
		)
		self.sprite2.scale = 2

	def on_mouse_motion(self, x, y, dx, dy):
		self.sprite2.width = x - self.sprite2.x
		self.sprite2.height = y - self.sprite2.y
		print(
			f'New Scale: {self.sprite2.scale} | {self.sprite2.scale_x:.3f}, {self.sprite2.scale_y:.3f}'
		)

	def enable(self):
		self.window.push_handlers(self.on_mouse_motion)

	def disable(self):
		self.window.remove_handlers(self.on_mouse_motion)


window = Window(640, 480)
window.add_scene(Scene1('Scene'))
window.run()
