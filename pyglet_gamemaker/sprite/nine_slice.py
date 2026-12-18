"""Module holding all nine-slice-related classes.

Currently holds `.NineSlice`, `.NineSliceSprite`.

Use `~pgm.sprite.{class}` instead of `~pgm.sprite.nine_slice.{class}`
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from pyglet.gl import GL_ONE_MINUS_SRC_ALPHA, GL_SRC_ALPHA, GL_TRIANGLES
from pyglet.image import AbstractImage
from pyglet.sprite import Sprite

if TYPE_CHECKING:
	from typing import Any

	from pyglet.graphics import Batch, Group
	from pyglet.graphics.shader import ShaderProgram
	from pyglet.image import ImageData, Texture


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

		self._image = image
		self.left_margin = left_margin
		self.right_margin = right_margin
		self.bottom_margin = bottom_margin
		self.top_margin = top_margin

		self.anchor_x, self.anchor_y = image.anchor_x, image.anchor_y

	def get_image_data(self) -> ImageData:  # noqa: D102
		return self._image.get_image_data()

	def get_texture(self, rectangle: bool = False) -> Texture:  # noqa: D102
		return self._image.get_texture(rectangle)

	def get_mipmapped_texture(self) -> Texture:  # noqa: D102
		return self._image.get_mipmapped_texture()

	def get_region(self, x: int, y: int, width: int, height: int) -> AbstractImage:  # noqa: D102
		return self._image.get_region(x, y, width, height)

	def blit(self, x: int, y: int, z: int = 0) -> None:  # noqa: D102
		return self._image.blit(x, y, z)

	def blit_into(self, source: Any, x: int, y: int, z: int) -> None:  # noqa: D102
		return self._image.blit_into(source, x, y, z)

	def blit_to_texture(  # noqa: D102
		self,
		target: int,
		level: int,
		x: int,
		y: int,
		z: int,
		internalformat: int | None = None,
	) -> None:
		return self._image.blit_to_texture(target, level, x, y, z, internalformat)  # type: ignore[arg-type]

	@property
	def margins(self) -> tuple[int, int, int, int]:
		"""LRBT margins of the nine-slice."""
		return self.left_margin, self.right_margin, self.bottom_margin, self.top_margin


class NineSliceSprite(Sprite):
	"""A Sprite tailored for a nine-sliced image.

	Supports scaling and setting width/height during runtime.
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
		nine_slice: NineSlice,
		x: float = 0,
		y: float = 0,
		z: float = 0,
		anchor: tuple[int, int] = (0, 0),
		blend_src: int = GL_SRC_ALPHA,
		blend_dest: int = GL_ONE_MINUS_SRC_ALPHA,
		batch: Batch | None = None,
		group: Group | None = None,
		subpixel: bool = False,
		program: ShaderProgram | None = None,
	) -> None:
		"""Create a nine-sliced sprite.

		Args:
			nine_slice (NineSlice):
				The nine-sliced image
			x (float, optional):
				x pos.
				Defaults to 0.
			y (float, optional):
				y pos.
				Defaults to 0.
			z (float, optional):
				z pos.
				Defaults to 0.
			anchor (tuple[int, int], optional):
				Anchor for image. Note this will affect all sprites using this image, use `NineSlice.get_region` to bypass.
				Defaults to (0, 0).
			blend_src (int, optional):
		OpenGL blend source mode. The default is suitable for compositing sprites drawn from back-to-front.
				Defaults to GL_SRC_ALPHA.
			blend_dest (int, optional):
				OpenGL blend destination mode. The default is suitable for compositing sprites drawn from back-to-front.
				Defaults to GL_ONE_MINUS_SRC_ALPHA.
			batch (Batch | None, optional):
				Batch for rendering.
				Defaults to None.
			group (Group | None, optional):
				Group for rendering.
				Defaults to None.
			subpixel (bool, optional):
		If True, allow floating-point coordinates/dimensions for the sprite.
				By default, coordinates/dimensions are restricted to integer values.
				Defaults to False.
			program (ShaderProgram | None, optional):
		A specific shader program to initialize the sprite with.
				By default, a pre-made shader will be chosen based on the texture type passed.
				Defaults to None.
		"""
		self.nine_slice = nine_slice
		nine_slice.anchor_x, nine_slice.anchor_y = anchor

		super().__init__(
			nine_slice._image,
			x,
			y,
			z,
			blend_src,
			blend_dest,
			batch,
			group,
			subpixel,
			program,
		)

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
			translate=('f', (self._x, self._y, self._z) * 16),
			scale=('f', (1, 1) * 16),
			rotation=('f', (self._rotation,) * 16),
			tex_coords=('f', self._get_tex_coords()),
		)

	def _get_vertices(self) -> tuple[int | float, ...]:
		if not self._visible:
			return (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0) * 9

		verts: list[int | float] = []
		left, bottom = -self._texture.anchor_x, -self._texture.anchor_y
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

	@property
	def position(self) -> tuple[float, float, float]:
		"""The (x, y, z) coordinates of the sprite, as a tuple."""
		return self._x, self._y, self._z

	@position.setter
	def position(self, position: tuple[float, float, float]) -> None:
		self._x, self._y, self._z = position
		self._vertex_list.translate[:] = position * 16  # type: ignore[union-attr]

	@property
	def x(self) -> float:
		"""X coordinate of the sprite."""
		return self._x

	@x.setter
	def x(self, x: float) -> None:
		self._x = x
		self._vertex_list.translate[:] = (x, self._y, self._z) * 16  # type: ignore[union-attr]

	@property
	def y(self) -> float:
		"""Y coordinate of the sprite."""
		return self._y

	@y.setter
	def y(self, y: float) -> None:
		self._y = y
		self._vertex_list.translate[:] = (self._x, y, self._z) * 16  # type: ignore[union-attr]

	@property
	def z(self) -> float:
		"""Z coordinate of the sprite."""
		return self._z

	@z.setter
	def z(self, z: float) -> None:
		self._z = z
		self._vertex_list.translate[:] = (self._x, self._y, z) * 16  # type: ignore[union-attr]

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
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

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
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]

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
		self._vertex_list.position[:] = self._get_vertices()  # type: ignore[union-attr]
