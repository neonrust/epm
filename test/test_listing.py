import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from episode_manager import config, display, epm
from episode_manager.context import Context
from episode_manager.utils import strip_ansi


class TestSeriesListing(unittest.TestCase):
	def setUp(self):
		self.ctx = Context(Mock(), Mock())
		self.ctx.db = Mock()
		self.episodes = [
			{'season': 1, 'episode': i, 'title': str(i), 'date': '2020-01-01'}
			for i in (1, 2)
		]
		self.series = {'episodes': self.episodes}

	def listing(self, command, args, options=None):
		self.ctx.command_arguments = args
		self.ctx.command_options = options or {}
		def select(db, **kwargs):
			self.selection = kwargs
			return []
		with patch.object(epm, 'refresh_series'), patch.object(epm.db, 'indexed_series', select), patch.object(epm, 'no_series'):
			command(self.ctx, width=100)
		return self.selection

	def test_info_includes_archived_titles_without_changing_show(self):
		self.assertIsNone(self.listing(epm.cmd_info, ['Twin', 'Peaks'])['state'])
		self.assertEqual(self.listing(epm.cmd_show, ['Twin', 'Peaks'])['state'], epm.State.ACTIVE)

	def test_unseen_recognizes_tag_and_keeps_title_fallback(self):
		self.ctx.db.series.return_value = self.series
		meta = {'title': 'Twin Peaks', 'tags': ['Drama'], 'unseen_episodes': 2}
		with patch.dict(config._app_config, {'tags': {'Drama': {'color': '123456'}}}):
			match = self.listing(epm.cmd_unseen, ['drama'])['match']
			self.assertTrue(match(self.ctx.db, '1', meta))
			self.assertFalse(match(self.ctx.db, '2', dict(meta, title='Drama', tags=[])))
			self.assertFalse(match(self.ctx.db, '1', dict(meta, unseen_episodes=0)))
			match = self.listing(epm.cmd_unseen, ['Twin', 'Peaks'])['match']
			self.assertTrue(match(self.ctx.db, '1', meta))
			match = self.listing(epm.cmd_unseen, ['Drama'], {'tags': 'Drama'})['match']
			self.assertFalse(match(self.ctx.db, '1', meta))

	def test_numeric_tag_does_not_hide_series_index(self):
		with patch.dict(config._app_config, {'tags': {'12': {'color': '123456'}}}):
			self.assertEqual(self.listing(epm.cmd_unseen, ['12'])['index'], 12)

	def test_last_hidden_only_when_fully_watched_and_archived(self):
		for archived, count, show in [(True, 2, False), (True, 1, True), (False, 2, True)]:
			with self.subTest(archived=archived, count=count):
				meta = {'seen': {'1:%d' % i: '2020-02-01' for i in range(1, count+1)}}
				if archived:
					meta['archived'] = '2021-01-01'
				output = StringIO()
				with redirect_stdout(output):
					display.print_seen_status(self.series, meta, width=100)
				self.assertEqual('Last:' in strip_ansi(output.getvalue()), show)

	def test_tag_restores_row_or_terminal_background(self):
		tag = {'name': 'Drama', 'color': '123456'}
		self.addCleanup(display.set_bg_color, display._current_bg_color)
		display.set_bg_color('\x1b[48;5;234m')
		self.assertTrue(display.format_tag(tag).endswith('\x1b[48;5;234m'))
		display.set_bg_color(None)
		self.assertTrue(display.format_tag(tag).endswith('\x1b[49m'))
