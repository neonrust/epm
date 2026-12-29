import unittest
from contextlib import redirect_stdout
from io import StringIO

from episode_manager import display
from episode_manager.utils import strip_ansi


class TestArchivedLast(unittest.TestCase):
	def setUp(self):
		self.episodes = [
			{'season': 1, 'episode': i, 'title': str(i), 'date': '2020-01-01'}
			for i in (1, 2)
		]
		self.series = {'episodes': self.episodes}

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
