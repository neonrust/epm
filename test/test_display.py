import unittest
from datetime import datetime
from unittest.mock import patch

from episode_manager.display import format_episode_title
from episode_manager.utils import strip_ansi


class TestEpisodeDisplay(unittest.TestCase):
	@patch('episode_manager.display.now_datetime', return_value=datetime(2025, 1, 1))
	def test_runtime_column_with_dates_and_estimates(self, _now):
		positions = set()
		for day in ('2024-12-31', '2025-01-01', '2025-01-02', '2025-01-20', '2025-06-01'):
			with self.subTest(day=day):
				episode = {'season': 1, 'episode': 2, 'title': 'Example', 'runtime': 42, 'date': day}
				row = strip_ansi(format_episode_title(None, episode, width=80, today=True))
				self.assertEqual(len(row), 80)
				positions.add(row.index('42min'))
		self.assertEqual(len(positions), 1)
