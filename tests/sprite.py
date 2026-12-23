from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.append(os.getcwd())

import pyglet
from pyglet.gl import *
from pyglet.graphics import Batch
from pyglet.image.animation import Animation as PygletAnimation
from pyglet.image.animation import AnimationFrame as PygletAnimationFrame
from pyglet.window import Window

from pyglet_gamemaker.sprite.animation import Animation, AnimationList
from pyglet_gamemaker.sprite.sprite import Sprite
from pyglet_gamemaker.sprite.sprite_sheet import SpriteSheet

#######################
# Testing SpriteSheet #
#######################

_script_home = Path(__file__).resolve().parent
_test_media_path = 'assets'
test_media_loader = pyglet.resource.Loader([_test_media_path], _script_home)

# Loading w/o yaml
sheet = SpriteSheet('SpriteSheet.png', 3, 1, top_down=False, loader=test_media_loader)
print(f'Lookup before naming: {sheet.lookup}')
sheet.name('Unpressed', 'Hover', 'Pressed')
print(f'Lookup after naming: {sheet.lookup}')
print(f'Single item: {sheet.item_dim}')
print(f'Cols: {sheet.cols}, Rows: {sheet.rows}')
print(f'Total Dim: {sheet.img.width}, {sheet.img.height}')
print()

# Loading w/ yaml
sheet = SpriteSheet.from_yaml('SpriteSheet.png', loader=test_media_loader)
print(f'Lookup before naming: {sheet.lookup}')
sheet.name('Unpressed', 'Hover', 'Pressed')
print(f'Lookup after naming: {sheet.lookup}')
print(f'Single item: {sheet.item_dim}')
print(f'Cols: {sheet.cols}, Rows: {sheet.rows}')
print(f'Total Dim: {sheet.img.width}, {sheet.img.height}')
print()

######################
# Testing Animations #
######################

window = Window()
batch = Batch()
glClearColor(0, 1, 0, 1)

# Manual animation from SpriteSheet
anim_sheet = SpriteSheet('SpriteSheet.png', 3, 1, loader=test_media_loader)
frames = [PygletAnimationFrame(frame, 1 / 3) for frame in anim_sheet.image_grid]
anim = PygletAnimation(frames)
sprite = Sprite('button', anim, 0, 480, batch=batch)
sprite.scale = 10

# Animation.from_file
anim2 = Animation.from_file_yaml('Animation.png', loader=test_media_loader)
sprite2 = Sprite('llama', anim2, 0, 0, batch=batch)
sprite2.scale = 10

# AnimationList
anim3 = AnimationList('AnimationList.png', loader=test_media_loader)
sprite_3s = []
x = sprite2.width
for name, anim in anim3.animations.items():
	sprite_3s.append(Sprite(name, anim, x, 100, batch=batch))
	sprite_3s[-1].scale = 10
	x += sprite_3s[-1].width

# Alias images
glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)


@window.event
def on_draw():
	window.clear()
	batch.draw()


pyglet.app.run()
