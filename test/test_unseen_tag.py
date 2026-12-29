import unittest
from unittest.mock import Mock, patch

from episode_manager import config, epm
from episode_manager.context import Context


class TestUnseenTag(unittest.TestCase):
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
