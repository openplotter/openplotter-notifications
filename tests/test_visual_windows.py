import unittest
from unittest.mock import Mock, patch

from openplotterNotifications.visualWindows import VisualWindows


class VisualWindowsTest(unittest.TestCase):
	def setUp(self):
		self.windows = VisualWindows()
		launcher = patch('openplotterNotifications.visualWindows.subprocess.Popen')
		self.launch = launcher.start()
		self.addCleanup(launcher.stop)
		self.launch.side_effect = lambda args: Mock(**{'poll.return_value': None})

	def show(self, state, path='notifications.battery', context='vessels.self', timestamp='t1'):
		self.windows.show(path, state, 'voltage', timestamp, context)

	def test_flickering_voltage(self):
		for i in range(100):
			self.show('alarm', timestamp=str(i))
			self.show('nominal', timestamp=str(i))
		self.assertEqual(self.launch.call_count, 2)

	def test_independent_notifications(self):
		self.show('alarm')
		self.show('alarm', 'notifications.engine')
		self.show('alarm', context='vessels.other')
		self.assertEqual(self.launch.call_count, 3)

	def test_reopen_after_exit(self):
		for code in (0, 1):
			with self.subTest(code=code):
				self.windows = VisualWindows()
				self.launch.reset_mock()
				self.launch.side_effect = [Mock(**{'poll.return_value': code}), Mock()]
				self.show('alarm')
				self.show('alarm', timestamp='t2')
				self.assertEqual(self.launch.call_count, 2)
				self.launch.assert_called_with(['openplotter-notifications-visual',
					'notifications.battery', 'alarm', 'voltage', 't2', 'vessels.self'])
