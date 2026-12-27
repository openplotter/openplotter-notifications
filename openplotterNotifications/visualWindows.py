import subprocess


class VisualWindows:
	def __init__(self):
		self.active = {}

	def show(self, path, state, message, timestamp, context):
		# A window can outlive a state change and refreshes its own message.
		for key, process in list(self.active.items()):
			if process.poll() is not None:
				del self.active[key]

		key = (context, path, state)
		if key not in self.active:
			self.active[key] = subprocess.Popen([
				'openplotter-notifications-visual', path, state, message, timestamp, context])
