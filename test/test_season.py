import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

from episode_manager import epm


class TestSeasonLabels(unittest.TestCase):
	def show(self, next_season=2, seen=True, hint=False):
		options = {'seen-episodes'}
		if hint:
			options.add('future-episode-hint')
		ctx = MagicMock(command_arguments=[], command_options={})
		ctx.has_option.side_effect = options.__contains__
		ctx.option.return_value = None
		ctx.db.__getitem__.return_value = {'title': 'Series', 'seen': {'2:1': True} if seen else {}}
		ctx.db.series.return_value = {'episodes': [
			{'season': 2, 'episode': 1, 'title': 'First', 'date': '2020-01-01'},
			{'season': next_season, 'episode': 2, 'title': 'Second', 'date': '2020-01-02'},
		]}
		out = io.StringIO()
		with patch.object(epm, 'refresh_series', return_value=(0, 0)), \
		     patch.object(epm.db, 'indexed_series', return_value=[(1, 'series')]), \
		     redirect_stdout(out):
			self.assertIsNone(epm.cmd_show(ctx, width=100))
		return out.getvalue()

	def test_seen_to_unseen_in_same_season(self):
		for hint in (False, True):
			with self.subTest(hint=hint):
				output = self.show(hint=hint)
				self.assertIn('First', output)
				self.assertIn('Second', output)
				self.assertEqual(output.count('S2'), 1)

	def test_different_seasons(self):
		output = self.show(next_season=3)
		self.assertEqual(output.count('S2'), 1)
		self.assertEqual(output.count('S3'), 1)

	def test_no_seen_episodes(self):
		self.assertEqual(self.show(seen=False).count('S2'), 1)
