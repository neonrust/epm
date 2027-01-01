import unittest
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
from unittest.mock import Mock, patch

from episode_manager import epm, utils
from episode_manager.context import Context
from episode_manager.styles import _g, _0


class TestUnseenCount(unittest.TestCase):
	def setUp(self):
		self.ctx = Context(Mock(), Mock())
		self.meta = {
			'title': 'Series', 'list_index': 1, 'total_episodes': 4,
			'seen': {'1:1': '2024-01-01'}, 'unseen_episodes': 3,
		}
		self.ctx.db['1'] = self.meta
		self.series = {'title': 'Series', 'episodes': [
			{'season': 1, 'episode': 1, 'title': 'Seen', 'date': '2024-01-01'},
			{'season': 1, 'episode': 2, 'title': 'Today', 'date': '2024-01-02'},
			{'season': 1, 'episode': 3, 'title': 'Later', 'date': '2024-01-03'},
			{'season': 1, 'episode': 4, 'title': 'TBA'},
		]}

	def run_command(self, *options, command=epm.cmd_show, args=(), ansi:bool=False) -> str:
		self.ctx.command_arguments = list(args)
		self.ctx.command_options = dict.fromkeys(options, True)
		out = StringIO()
		with patch.object(epm, 'refresh_series', return_value=(0, 0)), \
		     patch.object(self.ctx.db, 'series', return_value=self.series), \
		     patch.object(self.ctx, 'save'), \
		     patch.object(utils, '_now_datetime', datetime(2024, 1, 2)), \
		     redirect_stdout(out):
			self.assertIsNone(command(self.ctx, width=100))
		return out.getvalue() if ansi else utils.strip_ansi(out.getvalue())

	def test_highlight_when_a_later_unseen_episode_airs_today(self) -> None:
		self.meta['seen'].clear()
		self.meta['unseen_episodes'] = 4
		highlight = f'{_g}  2 unseen{_0}'
		self.assertIn(highlight, self.run_command(command=epm.cmd_unseen, ansi=True))
		for options in ((), ('terse',), ('details',)):
			with self.subTest(options=options):
				self.assertIn(highlight, self.run_command(*options, ansi=True))

	def test_no_highlight_if_todays_episode_was_seen(self) -> None:
		self.meta['seen'] = {'1:2': '2024-01-02'}
		output = self.run_command('terse', 'future-episodes', ansi=True)
		self.assertIn('3 unseen', output)
		self.assertNotIn(_g, output)

	def test_single_release_keeps_today_label(self) -> None:
		self.assertIn('TODAY', self.run_command())
		self.assertNotIn(_g, self.run_command('terse', ansi=True))

	def test_only_released_episodes_count(self):
		for option in ('details', 'terse'):
			with self.subTest(option=option):
				self.assertIn('1 unseen', self.run_command(option))
		self.assertIn('1 unseen', self.run_command(command=epm.cmd_unseen))
		self.assertEqual(self.meta['unseen_episodes'], 3)

	def test_hint_is_separate_from_the_count(self):
		output = self.run_command('future-episode-hint')
		self.assertIn('1 unseen', output)
		self.assertIn('Unseen: 1', output)
		self.assertIn('+1 future episodes', output)
		self.assertNotIn('Later', output)

	def test_future_is_explicit(self):
		self.assertIn('3 unseen', self.run_command('future-episodes'))
		self.assertIn('1 unseen', self.run_command())

	def test_no_count_when_caught_up(self):
		self.assertNotIn(' unseen', self.run_command(command=epm.cmd_mark, args=['1', 'next']))
		self.assertEqual(self.meta['unseen_episodes'], 2)
		self.assertNotIn(' unseen', self.run_command('terse'))
		self.assertIn('2 unseen', self.run_command('future-episodes'))

	def test_count_does_not_limit_the_progress_denominator(self):
		self.meta['active_status'] = 'ended'
		self.assertIn('25%  1 unseen', self.run_command('terse'))
