import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from episode_manager import db, epm


class TestUnmark(unittest.TestCase):
	def test_unmark_all_when_only_a_special_is_seen(self):
		self.addCleanup(db.set_dirty, db.is_dirty())
		series = {'title': 'Example', 'episodes': [
			{'season': 1, 'episode': 1, 'title': 'Pilot', 'date': '2020-01-01'},
			{'season': 'S', 'episode': 1, 'title': 'Extra', 'date': '2020-01-02'},
		]}
		meta = {'list_index': 1, 'seen': {'S:1': '2020-01-03'}}
		store = db.Database({db.meta_key: {}, '42': meta})
		store.series = Mock(return_value=series)
		store.recalc_meta('42')
		self.assertNotIn(db.meta_last_episode_key, meta)

		ctx = Mock(db=store, command_arguments=['1', 'all'])
		with patch.object(epm, 'refresh_series', return_value=(0, 0)), redirect_stdout(StringIO()):
			self.assertIsNone(epm.cmd_unmark(ctx, width=100))

		self.assertEqual(meta['seen'], {})
