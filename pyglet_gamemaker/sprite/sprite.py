"""Module holding Sprite class.

Use `~pgm.sprite.Sprite` instead of `~pgm.sprite.sprite.Sprite`
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from pyglet.gl import GL_ONE_MINUS_SRC_ALPHA, GL_SRC_ALPHA, GL_TRIANGLES
from pyglet.sprite import Sprite as PySprite

from pyglet_gamemaker.gui.widget import Widget
from pyglet_gamemaker.types import (
	FLOAT_REGEX,
	AnchorXDynamicPresetValues,
	AnchorYDynamicPresetValues,
)

if TYPE_CHECKING:
	from typing import Any

	from pyglet.graphics import Batch, Group
	from pyglet.graphics.shader import ShaderProgram
	from pyglet.image import AbstractImage

	from pyglet_gamemaker.sprite.animation import Animation

	from ..scene import Scene
	from ..types import Anchor, AnchorX, AnchorY, Point2D
	from ..window import Window


class Sprite(PySprite, Widget):
	"""A Sprite with pgm features (custom anchoring).

	Supports scaling and setting width/height.
	"""

	def __init__(
		self,
		ID: str,
		img: AbstractImage | Animation,
		x: float = 0,
		y: float = 0,
		window: Window | None = None,
		scene: Scene | None = None,
		batch: Batch | None = None,
		group: Group | None = None,
		anchor: Anchor = (0, 0),
		blend_src: int = GL_SRC_ALPHA,
		blend_dest: int = GL_ONE_MINUS_SRC_ALPHA,
		subpixel: bool = False,
		program: ShaderProgram | None = None,
	) -> None:
		"""Create a sprite.

		Args:
			ID (str):
				Name/ID of sprite
			img (NineSlice):
				The image
			x (float, optional):
				Anchored x position. Can be set through `Scene.WIDGET_POS` if scene is provided.
				Defaults to None.
			y (float, optional):
				Anchored y position. Can be set through `Scene.WIDGET_POS` if scene is provided.
				Defaults to None.
			window (Window, optional):
				Window for attaching self.
				Defaults to `scene.window` if scene is provided, else None.
			scene (Scene, optional):
				The scene the widget is from.
				Defaults to None.
			batch (Batch, optional):
				Batch for rendering.
				Defaults to `scene.batch` if scene is provided, else None.
			group (Group, optional):
				Group for rendering.
				Defaults to `scene.text_group` if scene is provided, else None.
			anchor (Anchor, optional):
				Anchor position. See `~pgm.gui.Widget` for more info on anchor values.
				Defaults to (0, 0).
			blend_src (int, optional):
				OpenGL blend source mode. The default is suitable for compositing sprites drawn from back-to-front.
				Defaults to GL_SRC_ALPHA.
			blend_dest (int, optional):
				OpenGL blend destination mode. The default is suitable for compositing sprites drawn from back-to-front.
				Defaults to GL_ONE_MINUS_SRC_ALPHA.
			subpixel (bool, optional):
				If True, allow floating-point coordinates/dimensions for the sprite.
				By default, coordinates/dimensions are restricted to integer values.
				Defaults to False.
			program (ShaderProgram | None, optional):
				A specific shader program to initialize the sprite with.
				By default, a pre-made shader will be chosen based on the texture type passed.
				Defaults to None.
		"""
		self.ID = ID
		self.scene = scene

		# Verify scene attrs
		self.window = self._verify_window(window)  # fmt: skip
		x, y = self._verify_pos(x, y)
		batch = self._verify_batch(batch)
		group = self._verify_group(group, attr_name='main_group')

		super().__init__(
			img,
			x,
			y,
			0,
			blend_src,
			blend_dest,
			batch,
			group,
			subpixel,
			program,
		)

		self._pos = self._x, self._y
		self.anchor = anchor

	def _create_vertex_list(self) -> None:
		self._vertex_list = self.program.vertex_list_indexed(
			4,
			GL_TRIANGLES,
			[0, 1, 2, 0, 2, 3],
			self._batch,  # type: ignore[arg-type]
			self._group,
			position=('f', self._get_vertices()),
			colors=('Bn', self._rgba * 4),
			translate=('f', (self._pos[0], self._pos[1], self._z) * 4),
			scale=('f', (1, 1) * 4),
			rotation=('f', (self._rotation,) * 4),
			tex_coords=('f', self._texture.tex_coords),
		)

	def _get_vertices(self) -> tuple[int | float, ...]:
		if not self._visible:
			return 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0

		img = self._texture
		x1 = -self._anchor[0]
		y1 = -self._anchor[1]
		x2 = x1 + (img.width * self.scale * self.scale_x)
		y2 = y1 + (img.height * self.scale * self.scale_y)

		if not self._subpixel:
			return (
				int(x1),
				int(y1),
				0,
				int(x2),
				int(y1),
				0,
				int(x2),
				int(y2),
				0,
				int(x1),
				int(y2),
				0,
			)

		return x1, y1, 0, x2, y1, 0, x2, y2, 0, x1, y2, 0

	def _set_translate(self) -> None:
		self._vertex_list.translate[:] = (self._pos[0], self._pos[1], self._z) * 4  # type: ignore[union-attr]

	def _set_scale(self) -> None:
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

	def _calc_anchor(self) -> None:
		anchor_x = self._anchor[0]
		anchor_y = self._anchor[1]

		# Dynamic
		if isinstance(self.raw_anchor[0], str):
			# Original dynamic anchor
			if self.raw_anchor[0] in AnchorXDynamicPresetValues:
				anchor_x = self.CONVERT_DYNAMIC[self.raw_anchor[0]] * self.width  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[0]):
				anchor_x = float(self.raw_anchor[0]) * self.width
			else:
				raise ValueError(
					f'"Text.anchor_x" must be either one of {AnchorXDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[0]}".'
				)
		# Static
		if isinstance(self.raw_anchor[0], float | int):
			anchor_x = self.raw_anchor[0]

		# Dynamic
		if isinstance(self.raw_anchor[1], str):
			# Original dynamic anchor
			if self.raw_anchor[1] in AnchorYDynamicPresetValues:
				anchor_y = self.CONVERT_DYNAMIC[self.raw_anchor[1]] * self.height  # type: ignore[index]
			elif re.fullmatch(FLOAT_REGEX, self.raw_anchor[1]):
				anchor_y = float(self.raw_anchor[1]) * self.height
			else:
				raise ValueError(
					f'"Text.anchor_y" must be either one of {AnchorYDynamicPresetValues} or a string representing a float, not "{self.raw_anchor[1]}".'
				)
		# Static
		if isinstance(self.raw_anchor[1], float | int):
			anchor_y = self.raw_anchor[1]

		self._anchor = anchor_x, anchor_y
		self._update_position()

		# Refresh position
		self.pos = self._pos

	def enable(self, *args: Any, **kwargs: Any) -> None: ...  # noqa: D102

	def disable(self) -> None: ...  # noqa: D102

	@property
	def x(self) -> float:
		"""X coordinate of the sprite."""
		return self._pos[0]

	@x.setter
	def x(self, x: float) -> None:
		self._pos = x, self._y
		self._x = x - self._anchor[0]
		self._set_translate()

	@property
	def y(self) -> float:
		"""Y coordinate of the sprite."""
		return self._pos[1]

	@y.setter
	def y(self, y: float) -> None:
		self._pos = self._x, y
		self._y = y - self._anchor[1]
		self._set_translate()

	@property
	def z(self) -> float:
		"""Z coordinate of the sprite."""
		return self._z

	@z.setter
	def z(self, z: float) -> None:
		self._z = z
		self._set_translate()

	@property
	def pos(self) -> Point2D:
		"""The *unrotated* anchor position."""
		return self._pos

	@pos.setter
	def pos(self, val: Point2D) -> None:
		self._pos = val
		self._x = val[0] - self._anchor[0]
		self._y = val[1] - self._anchor[1]
		self._set_translate()

	@property
	def position(self) -> tuple[float, float, float]:
		"""The (x, y, z) coordinates of the sprite, as a tuple."""
		return self._x, self._y, self._z

	@position.setter
	def position(self, position: tuple[float, float, float]) -> None:
		self._pos = position[0], position[1]
		self._x = position[0] - self._anchor[0]
		self._y = position[1] - self._anchor[1]
		self._z = position[2]
		self._set_translate()

	@property
	def anchor_x(self) -> float:
		"""X position of widget anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""
		return self._anchor[0]

	@anchor_x.setter
	def anchor_x(self, val: AnchorX) -> None:
		self.raw_anchor = val, self.raw_anchor[1]
		self._calc_anchor()

	@property
	def anchor_y(self) -> float:
		"""Y position of widget anchor offset.

		Can be set in px or dynamic.

		To set both `.anchor_x` and `.anchor_y`, use `.anchor`
		"""
		return self._anchor[1]

	@anchor_y.setter
	def anchor_y(self, val: AnchorY) -> None:
		self.raw_anchor = self.raw_anchor[0], val
		self._calc_anchor()

	@property
	def anchor(self) -> Point2D:
		"""Widget anchor offset.

		Can be set in px or dynamic.
		"""
		return self._anchor

	@anchor.setter
	def anchor(self, val: Anchor) -> None:
		self.raw_anchor = val
		self._calc_anchor()

	@property
	def scale_x(self) -> float:
		"""Scale factor on x-axis.

		Guarantees entire width is multiplied by scale_x, even though edges not scaled.
		"""
		return self.width / self._texture.width / self.scale

	@scale_x.setter
	def scale_x(self, scale_x: float) -> None:
		self.width = self._texture.width * scale_x
		self._set_scale()

	@property
	def scale_y(self) -> float:
		"""Scale factor on y-axis.

		Guarantees entire height is multiplied by scale_y, even though edges not scaled.
		"""
		return self.height / self._texture.height / self.scale

	@scale_y.setter
	def scale_y(self, scale_y: float) -> None:
		self.height = self._texture.height * scale_y
		self._set_scale()

	@property
	def scale(self) -> float:
		"""Base scale factor, multiplicative with scale_x and scale_y."""
		return self._scale

	@scale.setter
	def scale(self, val: float) -> None:
		self._scale = val
		self._set_scale()
