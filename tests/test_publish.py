"""tools/publish.py with stand-ins for devsync, g22 and the designer's answer. No network."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import publish  # noqa: E402


class PublishTest(unittest.TestCase):

  def go(self, devsync=(True, True), commits=('a', 'b'), statuses=(0,), answer=False, first=True):
    """The end of publish(); self.calls: what it did, in order."""
    self.calls = []
    devsync, commits, statuses = iter(devsync), iter(commits), iter(statuses)

    def step(name, values):
      return lambda *a: (self.calls.append(' '.join((name, *a))), next(values))[1]
    with mock.patch.multiple(publish, devsync=step('devsync', devsync), digrepo_commit=lambda: next(commits),
                             copy_and_publish=step('copy', statuses), yes=lambda q: answer):
      return publish.publish(first)

  def test_all_steps(self):
    self.assertEqual(self.go(), 'done')
    self.assertEqual(self.calls, ['devsync', 'copy', 'devsync'])

  def test_no_second_devsync_when_digrepo_has_not_changed(self):
    self.assertEqual(self.go(commits=('a', 'a')), 'done')
    self.assertEqual(self.calls, ['devsync', 'copy'])

  def test_copy_only(self):
    self.assertEqual(self.go(first=False, devsync=(True,)), 'done')
    self.assertEqual(self.calls, ['copy', 'devsync'])

  def test_nothing_is_published_when_the_machines_differ(self):
    self.assertEqual(self.go(devsync=(False,)), 'devsync_failed')
    self.assertEqual(self.calls, ['devsync'])

  def test_nothing_is_published_when_g22_is_away(self):
    self.assertEqual(self.go(commits=('',)), 'no_machine')
    self.assertEqual(self.calls, ['devsync'])

  def test_new_cells(self):
    self.assertEqual(self.go(statuses=(3, 0), answer=True), 'done')
    self.assertEqual(self.calls, ['devsync', 'copy', 'copy --accept-new', 'devsync'])
    self.assertEqual(self.go(statuses=(3,)), 'done_without')

  def test_failures(self):
    self.assertEqual(self.go(statuses=(1,)), 'publish_failed')
    self.assertEqual(self.go(statuses=(255,)), 'publish_failed')
    self.assertEqual(self.go(statuses=(3, 1), answer=True), 'publish_failed')
    self.assertEqual(self.go(devsync=(True, False)), 'second_failed')


if __name__ == '__main__':
  unittest.main()
