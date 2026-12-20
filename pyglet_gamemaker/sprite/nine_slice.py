"""Module holding all nine-slice-related classes.

Currently holds `.NineSlice`, `.NineSliceSprite`.

Use `~pgm.sprite.{class}` instead of `~pgm.sprite.nine_slice.{class}`
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from pyglet.gl import GL_ONE_MINUS_SRC_ALPHA, GL_SRC_ALPHA, GL_TRIANGLES
from pyglet.image import AbstractImage
from pyglet.sprite import Sprite

from pyglet_gamemaker.gui.widget import Widget
from pyglet_gamemaker.types import (
	FLOAT_REGEX,
	AnchorXDynamicPresetValues,
	AnchorYDynamicPresetValues,
	Color,
)

if TYPE_CHECKING:
	from typing import Any

	from pyglet.graphics import Batch, Group
	from pyglet.graphics.shader import ShaderProgram
	from pyglet.image import ImageData, Texture

	from ..scene import Scene
	from ..types import Anchor, AnchorX, AnchorY, Point2D
	from ..window import Window


class NineSlice(AbstractImage):
	"""A nine-sliced image.

	These are used to scale graphics without distorting the corners.

	To use on a Sprite, pass `NineSlice` object into `NineSliceSprite`.
	"""

	def __init__(
		self,
		image: AbstractImage,
		left_margin: int,
		right_margin: int,
		bottom_margin: int,
		top_margin: int,
	) -> None:
		"""Create a nine-sliced image.

		Args:
			image (AbstractImage):
				The image to slice
			left_margin (int):
				Number of pixels left unscaled on left
			right_margin (int):
				Number of pixels left unscaled on right
			bottom_margin (int):
				Number of pixels left unscaled on bottom
			top_margin (int):
				Number of pixels left unscaled on top
		"""
		super().__init__(image.width, image.height)

		self.image = image
		self.left_margin = left_margin
		self.right_margin = right_margin
		self.bottom_margin = bottom_margin
		self.top_margin = top_margin

		self.anchor_x, self.anchor_y = image.anchor_x, image.anchor_y

	def get_image_data(self) -> ImageData:  # noqa: D102
		return self.image.get_image_data()

	def get_texture(self, rectangle: bool = False) -> Texture:  # noqa: D102
		return self.image.get_texture(rectangle)

	def get_mipmapped_texture(self) -> Texture:  # noqa: D102
		return self.image.get_mipmapped_texture()

	def get_region(self, x: int, y: int, width: int, height: int) -> AbstractImage:  # noqa: D102
		return self.image.get_region(x, y, width, height)

	def blit(self, x: int, y: int, z: int = 0) -> None:  # noqa: D102
		return self.image.blit(x, y, z)

	def blit_into(self, source: Any, x: int, y: int, z: int) -> None:  # noqa: D102
		return self.image.blit_into(source, x, y, z)

	def blit_to_texture(  # noqa: D102
		self,
		target: int,
		level: int,
		x: int,
		y: int,
		z: int,
		internalformat: int | None = None,
	) -> None:
		return self.image.blit_to_texture(target, level, x, y, z, internalformat)  # type: ignore[arg-type]

	@property
	def margins(self) -> tuple[int, int, int, int]:
		"""LRBT margins of the nine-slice."""
		return self.left_margin, self.right_margin, self.bottom_margin, self.top_margin


class NineSliceSprite(Sprite, Widget):
	"""A Sprite tailored for a nine-sliced image.

	Supports scaling and setting width/height.
	"""

	INDICES = (
		# Bottom row
		0, 1, 5,	0, 5, 4,
		1, 2, 6,	1, 6, 5,
		2, 3, 7,	2, 7, 6,
		# Middle row
		4, 5, 9,	4, 9, 8,
		5, 6, 10,	5, 10, 9,
		6, 7, 11,	6, 11, 10,
		# Top row
		8, 9, 13,	8, 13, 12,
		9, 10, 14,	9, 14, 13,
		10, 11, 15,	10, 15, 14,
	)  # fmt: skip
	"""Defines index drawing order for nine-slice"""

	def __init__(
		self,
		ID: str,
		nine_slice: NineSlice,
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
		"""Create a nine-sliced sprite.

		Args:
			ID (str):
				Name/ID of sprite.
			nine_slice (NineSlice):
				The nine-sliced image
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
		group = self._verify_group(group, attr_name='UI_bg_group')

		self.nine_slice = nine_slice

		super().__init__(
			nine_slice.image,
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

	def update(  # noqa: D102
		self,
		x: float | None = None,
		y: float | None = None,
		z: float | None = None,
		rotation: float | None = None,
		scale: float | None = None,
		scale_x: float | None = None,
		scale_y: float | None = None,
	) -> None:
		translations_outdated = False

		# only bother updating if the translation actually changed
		if x is not None:
			self._x = x
			translations_outdated = True
		if y is not None:
			self._y = y
			translations_outdated = True
		if z is not None:
			self._z = z
			translations_outdated = True

		if translations_outdated:
			self._vertex_list.translate[:] = (self._x, self._y, self._z) * 16  # type: ignore[union-attr]

		if rotation is not None and rotation != self._rotation:
			self._rotation = rotation  # type: ignore[assignment]
			self._vertex_list.rotation[:] = (rotation,) * 16  # type: ignore[union-attr]

		scales_outdated = False

		# only bother updating if the scale actually changed
		if scale is not None:
			self._scale = scale
			scales_outdated = True
		if scale_x is not None:
			self._scale_x = scale_x
			scales_outdated = True
		if scale_y is not None:
			self._scale_y = scale_y
			scales_outdated = True

		if scales_outdated:
			self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

	def _create_vertex_list(self) -> None:
		self._vertex_list = self.program.vertex_list_indexed(
			16,
			GL_TRIANGLES,
			self.INDICES,
			self._batch,  # type: ignore[arg-type]
			self._group,
			position=('f', self._get_vertices()),
			colors=('Bn', self._rgba * 16),
			translate=('f', (self._pos[0], self._pos[1], self._z) * 16),
			scale=('f', (1, 1) * 16),
			rotation=('f', (self._rotation,) * 16),
			tex_coords=('f', self._get_tex_coords()),
		)

	def _get_vertices(self) -> tuple[int | float, ...]:
		if not self._visible:
			return (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0) * 9

		verts: list[int | float] = []
		left, bottom = -self._anchor[0], -self._anchor[1]
		for y in (
			bottom,
			bottom + self.nine_slice.top_margin,
			bottom + self.height - self.nine_slice.top_margin,
			bottom + self.height,
		):
			for x in (
				left,
				left + self.nine_slice.left_margin,
				left + self.width - self.nine_slice.right_margin,
				left + self.width,
			):
				verts.extend(
					(
						x if self._subpixel else int(x),
						y if self._subpixel else int(y),
						0,
					)
				)
		return tuple(verts)

	def _get_tex_coords(self) -> tuple[float, ...]:
		tc = self._texture.tex_coords
		u0, v0 = tc[0], tc[1]  # Bottom left coord
		u2, v2 = tc[6], tc[7]  # Top right coord
		du = (u2 - u0) / self._texture.width  # Get x ratio of texture region
		dv = (v2 - v0) / self._texture.height  # Get y ratio of texture region

		l, r, b, t = self.nine_slice.margins
		us = (u0, u0 + l * du, u2 - r * du, u2)  # Similar to x in .get_vertices()
		vs = (v0, v0 + b * dv, v2 - t * dv, v2)  # Similar to y in .get_vertices()

		tex_coords: list[float] = []
		for v_val in vs:
			for u_val in us:
				tex_coords.extend((u_val, v_val, 0.0))
		return tuple(tex_coords)

	def _set_translate(self) -> None:
		self._vertex_list.translate[:] = (self._pos[0], self._pos[1], self._z) * 16  # type: ignore[union-attr]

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
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

	@property
	def scale_y(self) -> float:
		"""Scale factor on y-axis.

		Guarantees entire height is multiplied by scale_y, even though edges not scaled.
		"""
		return self.height / self._texture.height / self.scale

	@scale_y.setter
	def scale_y(self, scale_y: float) -> None:
		self.height = self._texture.height * scale_y
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

	@property
	def scale(self) -> float:
		"""Base scale factor, multiplicative with scale_x and scale_y."""
		return self._scale

	@scale.setter
	def scale(self, val: float) -> None:
		self._scale = val

	@property
	def width(self) -> float:
		"""Width of *unrotated* NineScaleSprite."""
		# Manually add 3 sections to include scaling middle
		# 	w = l + (ht-r-l)*s*sx + r
		w = (
			self.nine_slice.left_margin
			+ ((self._texture.width - self.nine_slice.right_margin - self.nine_slice.left_margin) * self._scale * self._scale_x)
			+ self.nine_slice.right_margin
		)  # fmt: skip
		return w if self._subpixel else int(w)

	@width.setter
	def width(self, width: float) -> None:
		# Cannot set width below sum of margins (inside would be negative width)
		if self.nine_slice.left_margin + self.nine_slice.right_margin > width:
			self._scale_x = 0
		else:
			# Solve getter formula for self.scale_x
			# 	sx = (h-l-r) / ((ht-r-l)*s)
			self._scale_x = (
				(width - self.nine_slice.left_margin - self.nine_slice.right_margin)
				/ ((self._texture.width - self.nine_slice.right_margin - self.nine_slice.left_margin) * self._scale)
			)  # fmt: skip
		self._calc_anchor()

	@property
	def height(self) -> float:
		"""Height of *unrotated* NineScaleSprite."""
		# Manually add 3 sections to include scaling middle
		# 	h = b + (ht-t-b)*s*sy + t
		h = (
			self.nine_slice.bottom_margin
			+ ((self._texture.height - self.nine_slice.top_margin - self.nine_slice.bottom_margin) * self._scale * self._scale_y)
			+ self.nine_slice.top_margin
		)  # fmt: skip
		return h if self._subpixel else int(h)

	@height.setter
	def height(self, height: float) -> None:
		# Cannot set width below sum of margins (inside would be negative height)
		if self.nine_slice.bottom_margin + self.nine_slice.top_margin > height:
			self._scale_y = 0
		else:
			# Solve getter formula for self.scale_y
			# 	sy = (h-b-t) / ((ht-t-b)*s)
			self._scale_y = (
				(height - self.nine_slice.bottom_margin - self.nine_slice.top_margin)
				/ ((self._texture.height - self.nine_slice.top_margin - self.nine_slice.bottom_margin) * self._scale)
			)  # fmt: skip
		self._calc_anchor()

	######################################################
	# Copied From Pyglet.sprite.Sprite for Compatibility #
	######################################################

	@property
	def rotation(self) -> float:  # noqa: D102
		return self._rotation

	@rotation.setter
	def rotation(self, rotation: float) -> None:
		self._rotation = rotation  # type: ignore[assignment]
		self._vertex_list.rotation[:] = (self._rotation,) * 16  # type: ignore[union-attr]

	@property
	def opacity(self) -> int:  # noqa: D102
		return self._rgba[3]

	@opacity.setter
	def opacity(self, opacity: int) -> None:
		r, g, b, _ = self._rgba
		self._rgba = r, g, b, opacity
		self._vertex_list.colors[:] = self._rgba * 16  # type: ignore[union-attr]

	@property
	def color(self) -> tuple[int, int, int, int]:  # noqa: D102
		return self._rgba

	@color.setter
	def color(self, rgba: Color) -> None:
		# ValueError raised by unpacking if len(rgba) < 3
		r, g, b, *a = rgba
		new_color = r, g, b, a[0] if a else 255

		# Only update if we actually have to
		if new_color != self._rgba:
			self._rgba = new_color
			self._vertex_list.colors[:] = new_color * 16  # type: ignore[union-attr]
