"""Module storing default resources used in the package.

Use `~pgm.DefaultResources` instead of `~pgm.resources.DefaultResources`.
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path

import pyglet
from pyglet.gl import (
	GL_LINEAR,
	GL_NEAREST,
	GL_NEAREST_MIPMAP_LINEAR,
	GL_TEXTURE_MAG_FILTER,
	GL_TEXTURE_MIN_FILTER,
	glBindTexture,
	glTexParameteri,
)
from pyglet.image import Texture

from .sprite.sprite_sheet import SpriteSheet

__all__ = ['DefaultResources', 'set_min_mag_nearest', 'set_min_mag_default']

_script_home = str(Path(__file__).resolve().parent)

_media_folder = 'assets'  # Required because can be imported from anywhere
_default_resources_loader = pyglet.resource.Loader([_media_folder], _script_home)


class DefaultResources(Enum):
	"""The default resources of the package; are instances of SpriteSheet."""

	button = SpriteSheet(
		'Default Button.png',
		3,
		1,
		1,
		atlas=False,
		loader=_default_resources_loader,
	)
	circle_button = SpriteSheet(
		'Default Circle Button.png',
		3,
		1,
		1,
		atlas=False,
		loader=_default_resources_loader,
	)

	large_button = SpriteSheet(
		'Default Large Button.png',
		3,
		1,
		10,
		atlas=False,
		loader=_default_resources_loader,
	)
	large_circle_button = SpriteSheet(
		'Default Large Circle Button.png',
		3,
		1,
		10,
		atlas=False,
		loader=_default_resources_loader,
	)


def set_min_mag_nearest(tex: Texture) -> None:
	"""Set the current texture's min/mag filters to GL_NEAREST."""
	glBindTexture(tex.target, tex.id)
	glTexParameteri(tex.target, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
	glTexParameteri(tex.target, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
	glBindTexture(tex.target, 0)


def set_min_mag_default(tex: Texture) -> None:
	"""Set the current texture's min/mag filters to the default values, GL_NEAREST_MIPMAP_LINEAR/GL_LINEAR."""
	glBindTexture(tex.target, tex.id)
	glTexParameteri(tex.target, GL_TEXTURE_MIN_FILTER, GL_NEAREST_MIPMAP_LINEAR)
	glTexParameteri(tex.target, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
	glBindTexture(tex.target, 0)


set_min_mag_nearest(DefaultResources.button.value.img)
set_min_mag_nearest(DefaultResources.circle_button.value.img)
set_min_mag_nearest(DefaultResources.large_button.value.img)
set_min_mag_nearest(DefaultResources.large_circle_button.value.img)
