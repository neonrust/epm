import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from episode_manager import epm
from episode_manager.context import Context
from episode_manager.utils import strip_ansi


class TestArchivedInfo(unittest.TestCase):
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

	def test_info_displays_archives_with_incomplete_details(self):
		meta = {'title': 'Twin Peaks', 'list_index': 1, 'archived': '2021-01-01'}
		self.ctx.db.items.return_value = [('1', meta)]
		self.ctx.db.__getitem__ = Mock(return_value=meta)
		for fields in [{'overview': 'A mystery.'}, {'imdb_id': 'tt0098936', 'overview': ''}, {}]:
			with self.subTest(fields=fields):
				self.ctx.db.series.return_value = dict(self.series, **fields)
				self.ctx.command_arguments = ['Twin', 'Peaks']
				self.ctx.command_options = {}
				output = StringIO()
				with redirect_stdout(output), patch.object(epm, 'refresh_series', return_value=(0, 0)):
					self.assertIsNone(epm.cmd_info(self.ctx, width=100))
				text = strip_ansi(output.getvalue())
				self.assertIn('Twin Peaks', text)
				self.assertIn('Archived: 1', text)
				self.assertEqual('Overview:' in text, bool(fields.get('overview')))
