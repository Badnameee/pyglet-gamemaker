# ruff: noqa: D107

"""Stores all errors used internally."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from pathlib import PurePath
	from typing import Any

	from .types import HasID


class MissingConfigKey(KeyError):
	"""Missing configuration key in .yaml file."""

	#* Instance vars
	hierarchy: Any | tuple[Any, ...]
	"""Key hierarchy pointing to error"""

	def __init__(self, hierarchy: Any | tuple[Any, ...]) -> None:
		self.hierarchy = hierarchy

	def __str__(self) -> str:
		if isinstance(self.hierarchy, tuple):
			s = ' -> '.join(map(str, self.hierarchy))
		else:
			s = str(self.hierarchy)
		return f'{self.__class__.__name__}: {s}'


class InvalidConfigKeyType(TypeError):
	"""Invalid key type in .yaml file."""

	#* Instance vars
	hierarchy: Any | tuple[Any, ...]
	"""Key hierarchy pointing to error"""
	expected: type | tuple[type, ...]
	"""Expected type(s) of key"""
	actual: type
	"""Actual type of key"""

	def __init__(
		self,
		hierarchy: Any | tuple[Any, ...],
		expected: type | tuple[type, ...],
		actual: type,
	) -> None:
		self.hierarchy = hierarchy
		self.expected = expected
		self.actual = actual

	def __str__(self) -> str:
		if isinstance(self.hierarchy, tuple):
			s = ' -> '.join(map(str, self.hierarchy))
		else:
			s = str(self.hierarchy)

		s += '  |  Expected key type '
		if isinstance(self.expected, tuple):
			s += ' | '.join(type.__name__ for type in self.expected)
		else:
			s += self.expected.__name__

		s += f', got type {self.actual} instead.'
		return f'{self.__class__.__name__}: {s}'


class InvalidConfigValueType(ValueError):
	"""Invalid value type in .yaml file."""

	#* Instance vars
	hierarchy: Any | tuple[Any, ...]
	"""Key hierarchy pointing to error"""
	expected: type | tuple[type, ...]
	"""Expected type(s) of value"""
	actual: type
	"""Actual type of key"""

	def __init__(
		self,
		hierarchy: Any | tuple[Any, ...],
		expected: type | tuple[type, ...],
		actual: type,
	) -> None:
		self.hierarchy = hierarchy
		self.expected = expected
		self.actual = actual

	def __str__(self) -> str:
		if isinstance(self.hierarchy, tuple):
			s = ' -> '.join(map(str, self.hierarchy))
		else:
			s = self.hierarchy

		s += '  |  Expected value type '
		if isinstance(self.expected, tuple):
			s += ' | '.join(type.__name__ for type in self.expected)
		else:
			s += self.expected.__name__

		s += f', got type {self.actual.__name__} instead.'
		return f'{self.__class__.__name__}: {s}'


class InvalidConfigValue(TypeError):
	"""Invalid value in .yaml file."""

	#* Instance vars
	hierarchy: Any | tuple[Any, ...]
	"""Key hierarchy pointing to error"""
	expected_format: str
	"""Expected format of the value"""
	actual: Any
	"""Actual value"""

	def __init__(
		self, hierarchy: Any | tuple[Any, ...], expected_format: str, actual: Any
	) -> None:
		self.hierarchy = hierarchy
		self.expected_format = expected_format
		self.actual = actual

	def __str__(self) -> str:
		if isinstance(self.hierarchy, tuple):
			s = ' -> '.join(map(str, self.hierarchy))
		else:
			s = str(self.hierarchy)

		s += f'  |  Expected value of format "{self.expected_format}", got {self.actual} instead.'
		return f'{self.__class__.__name__}: {s}'


class InvalidConfigFile(RuntimeError):
	"""Invalid .yaml file."""

	#* Instance vars
	file_path: str
	"""Path to .yaml file"""
	validation_mode: str
	"""The mode of validation yaml file failed"""
	errors: list[Exception]
	"""All errors generated while parsing .yaml file"""

	def __init__(
		self, file_path: str, validation_mode: str, errors: list[Exception]
	) -> None:
		self.file_path = file_path
		self.validation_mode = validation_mode
		self.errors = errors

	def __str__(self) -> str:
		s = f'{len(self.errors)} config errors determined inside "{self.file_path}":\n'
		for error in self.errors:
			s += f'\n{error}'

		return s


class EmptyConfigFile(ValueError):
	"""Empty .yaml file."""

	#* Instance vars
	file_path: PurePath
	"""Path to .yaml file"""

	def __init__(self, file_path: PurePath) -> None:
		self.file_path = file_path

	def __str__(self) -> str:
		s = f'Empty config file at "{self.file_path}".'

		return s


class MissingAttr(TypeError):
	"""Class (usually widget/trigger) missing an attribute that could be supplemented by `scene` attr."""

	#* Instance vars
	obj: HasID
	"""Object in question"""
	attr_name: str
	"""Attribute name"""

	def __init__(self, obj: HasID, attr_name: str) -> None:
		self.obj = obj
		self.attr_name = attr_name

	def __str__(self) -> str:
		return f'{self.obj.__class__.__name__}(ID="{self.obj.ID}") must receive an value for {self.attr_name} or a scene to extract it from.'


class InvalidConfigFileStructure(RuntimeError):
	"""Invalid .yaml file structure (e.g. does not parse into a dictionary)."""

	#* Instance vars
	file_path: str
	"""Path to .yaml file"""
	expected: type | tuple[type, ...]
	"""Expected file parse type(s)"""
	actual: type
	"""Actual type of key"""

	def __init__(
		self,
		file_path: str,
		expected: type | tuple[type, ...],
		actual: type,
	) -> None:
		self.file_path = file_path
		self.expected = expected
		self.actual = actual

	def __str__(self) -> str:
		s = f'Config file at "{self.file_path}". '
		s += 'Expected value type '
		if isinstance(self.expected, tuple):
			s += ' | '.join(type.__name__ for type in self.expected)
		else:
			s += self.expected.__name__

		s += f', got type {self.actual.__name__} instead.'
		return f'{self.__class__.__name__}: {s}'
