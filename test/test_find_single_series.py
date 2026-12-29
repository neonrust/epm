import unittest
from unittest.mock import Mock, patch

from episode_manager import epm
from episode_manager.context import Context
from episode_manager.db import Database, find_single_series


class TestFindSingleSeries(unittest.TestCase):
	def setUp(self):
		self.db = Database({
			'1': {'title': 'Twin Peaks', 'list_index': 1, 'seen': {'1:1': '2021-01-01'}, 'last_episode': '1:1', 'unseen_episodes': 0},
			'2': {'title': 'Twin Towns', 'list_index': 2, 'unseen_episodes': 3},
			'3': {'title': 'Dark', 'list_index': 3, 'seen': {'1:1': '2021-01-01'}, 'unseen_episodes': 1, 'archived': '2021-01-01'},
		})

	def has_unseen(self, series_id, meta):
		return meta.get('unseen_episodes', 0) > 0

	def test_not_found(self):
		self.assertEqual(find_single_series(self.db, 'Lost', self.has_unseen, 'Nothing to do')[2], 'Series not found: Lost')

	def test_found_but_rejected_by_filter(self):
		for needle in ('Twin Peaks', '1'):
			with self.subTest(needle=needle):
				self.assertEqual(find_single_series(self.db, needle, self.has_unseen, 'Nothing to do'), (None, None, f'Nothing to do: {needle}'))

	def test_filter_narrows_title_matches(self):
		self.assertEqual(find_single_series(self.db, 'twin', self.has_unseen), (2, '2', None))
		self.assertEqual(find_single_series(self.db, 'twin'), (None, None, [(1, '1'), (2, '2')]))

	def test_mark_and_unmark_errors(self):
		for command, needle, message in (
			(epm.cmd_mark, 'peaks', 'No active series with unmarked episodes: peaks'),
			(epm.cmd_mark, 'dark', 'No active series with unmarked episodes: dark'),
			(epm.cmd_unmark, 'towns', 'No active series with marked episodes: towns'),
			(epm.cmd_mark, 'lost', 'Series not found: lost'),
		):
			with self.subTest(needle=needle):
				ctx = Context(Mock(), Mock())
				ctx.db = self.db
				ctx.command_arguments = [needle]
				self.assertEqual(str(command(ctx, width=100)), message)
