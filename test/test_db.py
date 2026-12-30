import unittest

from episode_manager import db

class TestDB(unittest.TestCase):
	def test_last_and_next_episode_after_marking_and_unmarking(self):
		store = db.Database({'42': {}})
		series = {'title': 'Example', 'episodes': [
			{'season': 1, 'episode': n, 'date': '2026-01-01'} for n in (1, 2)
		]}
		meta = store['42']
		meta[db.meta_seen_key] = {'1:1': '2026-01-02'}
		store._update_meta('42', series)
		self.assertEqual(meta[db.meta_last_episode_key]['episode'], '1:1')
		self.assertEqual(meta[db.meta_next_episode_key]['episode'], '1:2')

		meta[db.meta_seen_key]['1:2'] = '2026-01-03'
		store._update_meta('42', series)
		with self.subTest('all watched'):
			self.assertEqual(meta[db.meta_last_episode_key]['episode'], '1:2')
			self.assertNotIn(db.meta_next_episode_key, meta)

		meta[db.meta_seen_key].clear()
		store._update_meta('42', series)
		with self.subTest('none watched'):
			self.assertNotIn(db.meta_last_episode_key, meta)
			self.assertEqual(meta[db.meta_next_episode_key]['episode'], '1:1')

	def test_load(self):
		# test_file = 'test_db'
		# db.load(test_file)
		pass

