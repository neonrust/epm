import unittest

from episode_manager import display


class TestTagBackground(unittest.TestCase):
	def test_tag_restores_row_or_terminal_background(self):
		tag = {'name': 'Drama', 'color': '123456'}
		self.addCleanup(display.set_bg_color, display._current_bg_color)
		display.set_bg_color('\x1b[48;5;234m')
		self.assertTrue(display.format_tag(tag).endswith('\x1b[48;5;234m'))
		display.set_bg_color(None)
		self.assertTrue(display.format_tag(tag).endswith('\x1b[49m'))
